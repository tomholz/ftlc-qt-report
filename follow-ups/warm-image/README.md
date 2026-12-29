# Warm image: a compile server that stays alive and forks for each build

In scripts and raw files `<qt>` stands for our working folder; paths here are relative to this folder. Labels: **[M]** measured here, **[E]** estimated, **[R]** read in the source, **[N]** not checked.
Compiler: ftlc 0.5.0 with everything on (`scripts/l4.env`, `-O3`), plus `warm-image.patch`. Machine: 24 threads, 30 GB. All on 2026-12-28.

## Verdict

**It works, and it tops out at 1.3-2.4 s after an edit of one application file. That is 15 to 28 times faster than our 37 s build, but slower than the fork at every kind of edit on the application, and it holds 9 GB of memory all the time and 12-14 GB during a rebuild. Use the fork for development builds; do not develop this further for that purpose.**

- What it proves: with a live image and ready machine code, whole-program compilation does not have to repeat the 35 s. On the small Widgets program it equals the fork (0.3-0.7 s).
- What stops it: each rebuild still walks and rewrites a 126 MB program of 218,000 functions in one piece. Getting well below 1 s needs a different design (see "What bounds it").
- **It produced wrong code once, late in the work, after every earlier check had passed.** The bug is fixed and 19 of 19 QtCore tests now match, but treat this as a prototype.

## Headline numbers [M]

Seconds. "Ours" and "warm image" ran on the same copied sources, 12 back-end threads, cap 17,000 MB. The fork's figures are from [`../fork/`](../fork/README.md), measured earlier the same day, not repeated here.

| Application | ours, one command | fork | warm image |
|---|---|---|---|
| clean build | 36.7 / 37.2 / 37.1 | 23.3 / 23.8 | no program until the server is up: 45.5-46.2, then 1.4-2.4 |
| edit `ui/fieldvalidity.cpp` | same as clean | 0.47 / 0.45 | **1.46 / 1.34** (a) |
| edit `ui/mainwindow.cpp` | same | 0.66 / 0.65 | **1.51 / 1.30** (a) |
| edit `util/json_readers.cpp` | same | 1.15 / 1.06 | **2.26 / 1.97** (a) |
| any of 4 listed files | same | as above | 2.8 / 2.8 (server up in 49.0) |
| edit `poe/types/item.h` (66 files listed) | same | 3.6 / 3.6 | **5.9 / 5.9** (server up in 53.8) |
| any of all 135 application files listed | same | as above | 6.8-7.0 (server up in 68; 55 in an earlier run) |
| memory | 10.4 GiB while building | 3.9 GiB while building, 0 between | **8.5-9.4 GiB held all the time, 11.5-14.0 GiB during a rebuild, 13.2-14.7 GiB at server start** |

(a) The server was started with exactly this one file listed as "may change". Editing another file needs another server, or the longer list.

| Widgets program | ours, one command | fork | warm image |
|---|---|---|---|
| clean build | 12.5 / 12.5 | 10.9 | server up in 16.6 / 16.9 |
| edit `hello.cpp` | same as clean | 0.36-0.43 | **0.46 / 0.41, 0.69 / 0.49** |
| 19 test programs in its place (after the last fix) | | | 0.30-0.50, one 0.89 |
| memory | 4.2 GiB | not compared | 3.7 GiB held + 0.5 GiB per rebuild; 5.9 GiB at start |

- Memory here is the summed anonymous memory of parent and child (shared pages once), sampled every 20 ms; "at server start" and "ours" are the kernel's peak for the whole group, which includes file cache.
- After each reply the server spends another 0.6-0.8 s preparing (application); an edit sent within that time waits.
- The `hello.cpp` rows ran just before the last fix. A second set of application runs, also before it, gave fieldvalidity 1.31 / 1.28, mainwindow 1.51 / 1.40, json_readers 2.30 / 2.27, item.h 7.05 / 6.13, four files 2.5-2.8 s.

## Checked afterwards [M]

A second pass over this work, after the measurements above:

- `warm-image.patch` applies to the 0.5.0 everything-on source without rejects and gives the measured source tree; built with released 0.5.0 it gives the measured compiler byte for byte.
- The numbers in the tables match the raw files named under "Files".
- **The one-file rows rebuilt the file without a change.** Repeated with real edits (one added function, two versions, as in the fork's measurements; `raw/chk2-*.txt`):

  | One listed file | unchanged | edited |
  |---|---|---|
  | `ui/fieldvalidity.cpp` | 1.47 / 1.38 s | 1.41 / 1.44 s |
  | `util/json_readers.cpp` | 2.42 / 2.26 s | 2.25 / 2.35 s |

  So an edit costs what a rebuild without a change costs. The added function is not used, so the program's bytes are the same each time.
- First-window pictures (`raw/start/`): `oa1.png` (one command) and the warm rebuilds `z1` to `z5` are the same file; `oa4.png` (one command, edited button text) and `z6-v1.png` (the same edit through the server) are the same file. The edited log line is in `raw/start/z1-vis.iso.txt`.
- Without `FTLC_KEEP=1` (no ready code) the application's server comes up in 26 s, but the first rebuild needs more than the 17,000 MB cap and the server is stopped by it (one run, by mistake).

## The design

**What the parent holds.** You list the files that may change (`FTLC_TAIL`). The parent reads and analyses everything else once: Qt, the libraries, the rest of the application. It then compiles the machine code of every reachable function ahead (about 220,000 for the application), by forking copies that each compile a part and send the code back through a pipe. It never frees syntax trees.

**What a child does.** The parent forks; the child reads the listed files from disk, analyses them, finishes the program, compiles only new functions, takes the ready code for the rest, and writes a complete program.

**Why ready code stays valid.** In whole-program mode any function may depend on the whole program. So ready code is generated to hold for every program this server can make:
- Calls to things that can change (functions of the listed files, dispatchers of virtual calls and function pointers, exception and start-up code) go through a stub about which the optimiser assumes nothing.
- Global variables count as written, threads count as present, and constants are not carried through the whole program.
- Where a table grows with the program (function pointers, start-up code), the parent makes the fixed part and the child a small function in front.
- Coroutines are never kept: a coroutine and its helper functions must be compiled together. The application has 573 such functions.

**What invalidates the image.** The server compares size and time of every file it read, and answers "restart" when one outside the list changed. It also refuses when a listed file is the first to use exceptions, coroutines or a standard header, or asks for new instruction-set options. [R] [N: each refusal]

**Switches**, all off by default: `FTLC_SERVE=<fifo>`, `FTLC_TAIL=<file:file...>`, `FTLC_KEEP=1` (ready code). With all off the compiler writes the same Widgets program, byte for byte, as before the patch [M].

## Where the time goes [M]

Seconds, one rebuild each, from `raw/f2.txt`, `raw/f4.txt`, `raw/f5.txt` (runs just before the last fix, which touches one test in one pass).

| Step | fieldvalidity | json_readers | item.h, 66 files |
|---|---|---|---|
| read the listed files | 0.08 | 0.16 | 0.42 |
| analyse them | 0.02 | 0.04 | 1.71 |
| template bodies, dispatchers | 0.03 | 0.74 | 0.48 |
| rest of the program's end (exceptions, start-up) | 0.14 | 0.17 | 0.39 |
| make intermediate code, collect ready code | 0.38 | 0.33 | 1.00 |
| optimise and generate new functions | 0.19 | 0.31 | 1.45 |
| join ready code, write the program | 0.42 | 0.53 | 0.50 |
| **total** | **1.26** | **2.27** | **5.94** |
| functions made / reused | 523 / 217,671 | 1,055 / 214,568 | 8,766 / 219,953 |

**What bounds it.**
- *One small file, 1.3 s*: about 1 s does not depend on the edit. It is spent finding, joining, placing and writing 218,000 unchanged functions, and passing over 2 million function records.
- *`json_readers.cpp`*: 0.6 s more is template expansion of the JSON library on one thread.
- *`item.h`*: analysing 66 files one after another on one thread, then 8,766 functions. The fork does these in parallel.

**The redesign needed to go lower**: ready code already linked at fixed addresses, so a child writes only its own functions and patches a few tables. That is an incremental linker, which the fork already has in effect.

## What each step gained [M]

Widgets, after an edit; application with four listed files. Single sessions, usually two runs.

| Change | Widgets, s | application, s |
|---|---|---|
| old prototype on 0.4.28 | 5.1-5.6 (7.6 GB) | not run |
| on 0.5.0, no ready code | 3.2 / 3.4; 4.6 in a later run (7.2 GB) | |
| ready code for all calls, stubs | 1.0-1.2 | 6.1 / 5.8 |
| exception facts settled in the parent, no writes to inherited records | 1.3 | 4.8 / 4.4 |
| fixed part + small addition for function pointers and start-up | 0.74 / 0.85 | 3.5 / 3.6 |
| parallel joining; short records for kept functions | 0.56 / 0.48 | 2.8 / 2.8 (child 5.5 -> 3.1 GB) |
| list only the one file being edited | | 1.66 / 1.60 (fieldvalidity) |
| skip finished functions in whole-program passes | 0.40 / 0.43 | 1.52 / 1.42 (fieldvalidity) |

## Checks

| Check | Result |
|---|---|
| All switches off, Widgets program | same bytes as the 0.5.0 everything-on compiler [M] |
| 19 QtCore tests, each built as an edit through one server | **19 of 19 print what GCC's programs print** [M] |
| 19 QtCore tests, normal use of the patched compiler | 19 of 19, both with the default switches and with everything on [M] |
| Widgets program before and after the edit | right text and colours, exit 0; repeated rebuilds give the same bytes [M] |
| Application after edits, started without network | runs until stopped after 10 s; same log lines as the one-command program; first window pixel-identical [M] |
| Edited log line in `main.cpp` | appears in the log [M] |
| Edited button text in `logindialog.cpp` | appears; picture identical to a one-command build of the same edit [M] |
| Small programs: threads, exceptions, thread-local variables, coroutines; an empty file (the old fault) | right [M] |
| The application's own 189 test commands; use beyond the login window; HTTPS | **[N]** |

- **Not the same bytes as a one-command build**, by design: function order, dispatchers and inlining differ. Program size 34.0 against 32.0 MB (Widgets).
- **The program is a little slower.** Five small Qt loops, best of 15, one run each: strings 10.4 against 9.1 ms, hash and sort 11.0 / 10.7, regular expressions 2.75 / 2.61, widgets 4.6 / 3.7, painting 9.7 / 9.3. So 2 to 24%, not repeated.

**The wrong-code bug.** `h["7"] = 3` on a `QHash<QString,int>` crashed. A pass that turns small returned structs into registers stops early if no function of the program needs it. In a child most functions are missing from its list, so calls to ready code were left in the old form. Fixed in `scripts/port43.py`. The application rebuilds did not show it. Other passes could hide the same kind of mistake; I read through the obvious ones and found none.

**The self-check is weak.** `FTLC_KEEP=v` compiles everything again and compares. It now reports about 7,400 of 35,800 functions as different, because functions compiled in parts are inlined differently. I believe these are valid variants, but the check can no longer prove it.

## Limits

- Listing more files costs time on every rebuild, even when nothing changed: 1 file 1.4 s, 4 files 2.8-3.3 s, 66 files 5.8 s, all 135 files 7.5 s.
- Listed files go last. A file left in the parent that needs a type completed only by a listed file fails: with `item.h`'s 65 users listed, `optional<poe::StashTab>` was incomplete. Adding the users of `json_readers.h` and `stashrepo.h` (66 files in all) fixed it.
- Start-up code of listed files runs after the parent's. Programs with their own `malloc`, or ordered start-up attributes in listed files, may behave differently [N].
- 13.6-15.0 GB peak at server start: with a browser and an editor open this barely fits in 30 GB, and a second big build does not.

## What it would take in ftlc itself

1. Every whole-program pass must know that some functions are present only as finished code. The patch does this case by case, which is how the bug above arose.
2. Fixed addresses for ready code and an incremental writer (removes most of the constant 1 s) [E].
3. Parallel analysis of files (needed for headers).
4. A list of changeable files that adapts: start a second-level image for the file being edited. Not built; the one-file rows show what it would give, at about 45 s to rebuild such an image today.

## Estimate only: fork after the common headers, one worker per core, for clean builds [E]

- Our build spends about 7 s reading, 20 s analysing on one thread and 6 s in the back end. Only the analysis would gain.
- **Reusable from this work**: forking a prepared compiler, compiling functions in parts in forked copies, sending code back through pipes, stubs, code that holds without knowing the whole program.
- **Missing**: a merge. Here all references point into the parent's memory, valid in every child. Functions and types created in two workers have no common identity, so they need stable names, duplicate removal for template functions, and merged tables for virtual calls, function pointers and exceptions. That is an object format and a linker, which the fork has.
- Workers would repeat template expansion. The fork needs about 4.5 times our processor time for that reason and ends at 23.5 s. I would expect 15-25 s, so little or no gain over the fork for much more work.

## Files

- `warm-image.patch`: against the 0.5.0 everything-on source (clean 0.5.0 plus `baseline-0.5.0.patch` and `everything-on-baseline-0.5.0.patch` from [`kit/patches/` of the tag `with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases/kit/patches)), apply with `patch -p1` inside `src`. Built with released 0.5.0 it gives the measured compiler byte for byte (checked twice, see below).
- `scripts/`: `warm.py` (driver), `app.sh`, `widgets.sh`, `onecmd.sh`, `core19-warm.sh`, `start.sh`, `ident.sh`; `port*.py` are the patch's steps in order.
- `raw/`: final runs `z1`-`z6`, `g1`, `g2`, `j1` (tests), `oa2`-`oa4`, `ow1`, `ow2` (one command); before the last fix `f1`-`f6`; `start/` logs and pictures; `bench.txt` shows the crash.
- Not published: built compilers and programs, the copy of the application's sources, six raw files over 0.5 MB (`h2`, `k5v`, `k6v`), and the start-up pictures of runs before the last fix.
