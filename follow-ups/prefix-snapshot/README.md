# Reading the shared headers once in the fork's separate mode: a prefix snapshot

Labels: **[M]** measured here, **[E]** estimated from measured numbers, **[R]** read in the source, not run, **[N]** not checked.
Machine: 24 threads (8 fast and 16 slow cores), 30 GB, x64 Linux. Measured on 2026-12-29. Part of the [follow-ups](../README.md) to the main report.
Compiler: the fork `pakompom/ftlc` as tested in [`../fork/`](../fork/README.md) (commit `13009c1` plus nine fixes, called `fk4` below), and a prototype on top of it. Every run of the fork, and of programs it built, was in a sandbox without network.

Work is given in **user-space instructions** (`scripts/emulation/icount.c`, both kinds of core counted). They repeat to five digits whatever else the machine does. Seconds are from a quiet machine, three runs for single edits and two for batches, unless a row says "under load".

## Result

The question: the fork rebuilds this Qt application in 0.3 to 4 s after an edit, but every process reads its headers again. Can the headers be read once, and what would then bound an edit?

- **The prototype is exact and halves the work.** A snapshot process parses a prefix header once and forks one child per source file. All 121 application objects and all 229 QtCore objects are byte-identical to compiling each file alone with the header as a forced include; the application built this way passes its 189 test programs. Instructions for the application's 120 files fall from 186.3 to 99.2 x10^9 (-47%), for QtCore's 228 files from 186.7 to 84.7 (-55%) [M].
- **As built, it saves almost no time.** All 120 files: 4.63 s without and 4.62 s with, at 24 jobs; 7.9 s and 7.4 s on 4 fast cores. One edited file: 0.27-0.29 s and 0.27-0.30 s [M].
- **We measured why.** The prototype's dependency records and one file compiled out of turn give back what the children save (section 5); an instruction costs more in a forked child, mostly through page faults from whole-unit passes at the end of the unit (section 5); and a single edit is bounded by work outside the compile (section 6).
- **One edit takes 0.28 s, of which about 0.25 s does not depend on the edit:** scanning the inputs, reading in 2,145 unchanged objects and writing the program. Resident link state would help the edit loop more than a faster compile [M for the timeline, E for the gain].
- **Two cheap gains found on the way:** starting the heaviest sources first saves 0.6 to 1.0 s of a batch, and `SOURCE_DATE_EPOCH` stops one file from being compiled by every build (section 7) [M].

## 1. Before building anything: how much of a compile is headers

Each of the application's own sources compiled alone to an object, three ways: as it is; behind `-include prefix.h`, a header that includes the 198 library headers the application names (Qt, the standard library, glaze, spdlog, QCoro); and behind `prefix2.h`, which adds the application's own 155 headers. "Left" is that compile minus the compile of the prefix alone: an estimate of what a process forked after the prefix would still do. 119 of 120 sources (section 8 has the one that fails). 10^9 instructions, `-O3` [M]:

| | Sum | Median file | Share of today |
|---|---:|---:|---:|
| each file alone | 187.6 | 1.19 | 100% |
| left after `prefix.h` (alone: 2.90) | 77.0 | 0.25 | 41% |
| left after `prefix2.h` (alone: 3.50) | 67.5 | 0.17 | 36% |

Two files hold the sums up with their own code, not their headers: `util/json_readers.cpp` 19.5 -> 18.4 and `util/json_writers.cpp` 9.4 -> 8.2 (JSON templates).

The same for Qt's own sources, with a prefix made mechanically per module: the headers that at least a given share of the module's sources read (from `-MD`), ordered by mean position, minus four per module that have no guard of their own. All 713 sources compile behind their module's prefix [M]:

| Module | Sources | Each alone | Left, headers read by 50% | Left, headers read by 20% |
|---|---:|---:|---:|---:|
| corelib | 228 | 190.1 | 74.5 (39%) | 58.8 (31%) |
| gui | 227 | 333.1 | 143.2 (43%) | 88.9 (27%) |
| widgets | 169 | 407.5 | 99.4 (24%) | 89.2 (22%) |
| network | 89 | 94.3 | 29.1 (31%) | 22.6 (24%) |
| all four | 713 | 1025.0 | 346.1 (34%) | 259.5 (25%) |

This subtraction is optimistic: section 4 shows what a real child costs. Scripts: `scripts/emulation/split.py`, `qtsplit.py`, `ic_table.py`. Raw: `raw/emulation/`.

## 2. The prototype

`prefix-snapshot.patch`: 13 files, 846 lines added, 60 removed, of which about 100 are measurement only. It applies with `patch -p1` to the source of `fk4` (fork `13009c1` with `../fork/fork-13009c1-to-tested.patch`). Linux and C++ only.

Options, with `--separate`:
- `--prefix=<header>`: the C++ sources after it are compiled as if they began with `#include "<header>"`.
- `--no-prefix`: the sources after it have none.
- `--prefix-server`: the snapshot stays as a process that later builds of the same command ask.

How it works [R]:
- The driver groups the dirty sources by prefix and forks a snapshot process per group, which compiles a unit that is the prefix alone. At the end of that unit the parser calls a hook that forks a child per source. The child adds its source as one more file of the unit, lexes it with the kept preprocessor state, copies the tokens into a gap reserved after the prefix's tokens, continues the parse and the rest of the compile, and writes its object and dependency record.
- At the end of the prefix the parent parses the function bodies the prefix has asked for, once. This is the trade of Clang's `-fpch-instantiate-templates`: a template the prefix instantiates does not see declarations that only the source adds. No source of the application or of QtCore depends on that [M].
- A child that cannot continue soundly (coroutines or plugins in the source but not in the prefix, a target pragma, no token room) writes a note and the driver compiles that source alone. None did here [M].
- Four things had to be made independent of how the unit was read, to get the same bytes: the library image is loaded with all records; the private unit name in anonymous-namespace names is a stand-in during the parse and replaced when the object is written; string literals inside template-argument keys are numbered by first mention; the intrinsic macro text is always appended.
- Resident form: the snapshot detaches, listens on a Unix socket in the build's cache folder (mode 0600) and compiles the sources a later build sends. Before each request it checks every file and failed lookup of the prefix parse and leaves if one changed; the build then makes a new snapshot.

`test-switches.patch` (on top; 83 changed lines) adds what section 5 and 6 measured with and nothing else: `PFX_FIRST=<words>` starts sources whose path contains a word first, `PFX_QUICK_EXIT=1` lets children leave without the destructors of the globals, `PFX_LAPS=1` prints when the parts of the driver's compile phase end, and the count file gets fork and reap times.

## 3. Checks [M]

All with the prototype as in `prefix-snapshot.patch`; output in `raw/final-main-session.txt`.

| Check | Result |
|---|---|
| 119 application sources, one without prefix and the runtime: each alone behind the forced include, against the snapshot | 121 of 121 objects byte-identical, for `prefix.h` and for `prefix2.h` |
| the same through the resident snapshot | 121 of 121, both prefixes |
| whole application (993 sources) built through the snapshot, both prefixes | same first window as the earlier builds; 189 of 189 test programs, 3,424 checks |
| QtCore's 228 sources with Qt's own `qt_pch.h` | 229 of 229 objects byte-identical; none fell back |

Not checked: the tests and the first window of a program whose objects came from the *resident* snapshot (the byte comparison covers those objects) [N]. The objects of a compiler with `test-switches.patch` were not compared again [N].

## 4. Work and time

Work, 10^9 instructions [M]:

| | Each file alone | Snapshot, `prefix.h` | Snapshot, `prefix2.h` | Section 1 said |
|---|---:|---:|---:|---:|
| prefix parsed once | | 2.86 (0.39 s, 410 MB) | 3.46 (0.45 s, 442 MB) | 2.90 / 3.50 |
| child, median | 1.21 | 0.42 | 0.34 | 0.25 / 0.17 |
| application, 120 sources | 186.3 | 99.2 (-47%) | 91.3 (-51%) | |
| QtCore, 228 sources, `qt_pch.h` | 186.7 | 84.7 (-55%) | | |

A child costs more than section 1 estimated because it repeats a fixed tail that the subtraction removed. An empty source after `prefix.h` costs 0.17: end-of-unit passes 0.07, and 0.09 of code generation for what the prefix itself emits (its object is 262 KB with 1,600 symbols, against 16 KB and 91). Every object carries that, and the program grows from 48.0 to 49.4 MB.

Time after an edit, application linked, `SOURCE_DATE_EPOCH` set (section 7), snapshot resident [M]:

| Edit | Alone, 24 jobs | Snapshot, 24 jobs | Alone, 4 fast cores | Snapshot, 4 fast cores |
|---|---|---|---|---|
| nothing | 0.068 s | 0.063 s | 0.066 s | 0.065 s |
| `ui/fieldvalidity.cpp` | 0.27-0.29 s | 0.30 s | 0.26-0.27 s | 0.25-0.26 s |
| `ui/mainwindow.cpp` | 0.52-0.53 s | 0.41-0.44 s | 0.51-0.52 s | 0.40-0.41 s |
| `util/json_readers.cpp` | 0.91-0.92 s | 0.93-0.94 s | 1.15 s | 1.16-1.18 s |
| `poe/types/item.h` (65 sources) | 3.77-3.82 s, CPU 36 s | 3.78 s, CPU 24 s | 6.03 s, CPU 18.8 s | 5.72-5.73 s, CPU 15.7 s |
| all 120 sources | 4.63-4.64 s, CPU 51 s | 4.62 s, CPU 37 s | 7.88-7.95 s, CPU 26.6 s | 7.39-7.49 s, CPU 22.0 s |

"4 fast cores": the run pinned to four of the eight fast cores, 4 jobs. `prefix.h` throughout.

Further rows, under load (other builds were running; instructions are firm, seconds within a few percent of the quiet runs where both exist) [M]:

| | |
|---|---|
| one edit of `ui/fieldvalidity.cpp` without the resident process | 0.53 s (4.40 x10^9 instructions against 2.26): the one dirty source parses the prefix itself |
| `poe/types/item.h` with `prefix2.h`, which contains it | all 121 sources rebuild with a new snapshot, 4.8-4.9 s. A prefix of headers that are edited is a bad trade |
| memory the resident process holds | 412 MB (`prefix.h`), 446 MB (`prefix2.h`); no growth over 15 requests |
| peak of anonymous memory added by a rebuild of all 120 | 2.8-2.9 GB alone, 2.75-3.3 GB with a prefix |
| clean build of the whole application, quiet machine, one run each | 22.5 s alone, 24.7 s with `prefix.h` on the application's 119 sources |

## 5. Why half the instructions is not half the time [M]

Measured with `test-switches.patch`. Raw: `raw/edits/ed-x3*`.

**1. A heavy file starts late, in both builds.** `util/json_readers.cpp` takes 2.2 s on one thread and comes late in the command. Starting it and `json_writers.cpp` first helps both builds alike, so it is a gain of its own (section 7) and not the explanation.

**2. The prototype's driver gives back what the children save.** All 120 sources, 24 jobs, heavy files first:

| | Alone | Resident snapshot |
|---|---:|---:|
| all children done after | 3.42 s | 2.88 s |
| the one file that cannot take the prefix, compiled afterwards | | +0.23 s |
| folding the children's dependency records into the graph, one thread | 0.33 s | 0.87 s |
| compile phase | 3.76 s | 4.03 s |

Each snapshot child writes a record that repeats everything the prefix looked at: about 68,800 entries and 6.6 MB per source (788 MB for 119), against 25,600 entries and 2.4 MB. Writing the prefix's part once, and compiling the opt-out file beside the others, would give about 3.2 s against 3.76 s [E from the rows above, not built]. The 0.33 s is in the unchanged fork too: 9% of that rebuild.

**3. An instruction costs more in a child.** On 4 fast cores the children's CPU time falls from 25.7 s to 19.4 s (-25%) for 49% fewer instructions. System time rises from 2.7 s to 4.6 s, with 3.9 million page faults against 0.44 million, and the user time per instruction is about a quarter higher. A child takes about 27 thousand faults even for an empty source: 14.6 thousand in the block of the end-of-unit code that ends with `finish_exceptions`, 7.2 thousand in the destructors at the end of `compile()`. From reading the code, the first is the loop that sets `may_throw` on every function without a body, which writes to every page that holds one [R]. Whole-unit passes at the end of the unit are what a forked child should not run again.

**4. Not the cause:** the `fork()` call (0.2 ms per child), the destructors of the globals at exit (`PFX_QUICK_EXIT`: no change), idle job slots (on 4 cores the server's 119 children take 5.26 s and their lifetimes sum to 20.8 s). From a child's last line to its being reaped takes 7.6 ms.

## 6. What bounds one edit [M]

`ui/fieldvalidity.cpp`, 24 jobs. Times in ms:

| | Alone | Resident snapshot |
|---|---:|---:|
| scan of the 2,146 inputs | 40-44 | 43-44 |
| compile of the file | 142-155 | 112-120 (check of the prefix's files 23, child 76-84, reaping 8) |
| the reader thread beside it: 2,145 other objects read, `linker.prepare` | done after 117-121 | done after 117-120 |
| folding the child's dependency record | | 18-26 |
| link | 52-53 | 52-67 |
| whole build | 270-290 | 270-300 |

Reading in the unchanged objects takes about 120 ms and today hides behind a 150 ms compile. The snapshot brings the compile to the same 120 ms and then loses 20 ms to the record. A compile that took no time would still leave scan 44 + reading-in 120 + link 53 + about 35 of start and exit: about 0.25 s.

Estimate for one ordinary edit with the snapshot and with the bound link inputs kept in a resident process: about 0.2 s; with file watching in place of the scan and an incremental link, 0.1 to 0.15 s [E, nothing built].

## 7. Two cheap gains

**Heaviest sources first** [M, with `PFX_FIRST=json_readers,json_writers`]. Batches start sources in the order of the command. `json_readers.cpp` is 5 KB of text, so the driver's size rule for a dominant source does not see it.

| | Command order | Heaviest first |
|---|---:|---:|
| all 120 sources, 24 jobs | 4.63 s | 4.06-4.09 s |
| all 120 sources, 4 fast cores | 7.9 s | 7.10-7.18 s |
| `item.h` (65 sources), 24 jobs | 3.77-3.82 s | 3.54-3.59 s |
| `item.h`, 4 fast cores | 6.03 s | 5.04-5.07 s |
| all 120 through the resident snapshot, 24 jobs | 4.62 s | 3.95-4.19 s |
| the same, 4 fast cores | 7.4 s | 6.50-6.64 s |

The compile time of each source in the previous build, kept in the dependency graph, would give the order in general [E].

**`SOURCE_DATE_EPOCH`** [M]. The application's `main.cpp` uses `__DATE__` and `__TIME__`, so the fork rightly compiles it in every build: a build with nothing changed takes 0.37 s instead of 0.07 s, and one edit 0.45 to 0.49 s instead of 0.27 to 0.29 s. With the variable set the file stays clean, without a source change.

Also measured: at `-O0` the application's 120 sources cost 144.3 against 189.2 x10^9 instructions; the median file hardly moves (1.21 -> 1.05), `json_readers.cpp` goes from 19.5 to 7.4. An unoptimised build of the two JSON files would lower the floor of every batch that contains them.

## 8. What failed, and limits

- `ui/modsfilterform.cpp` does not compile behind either prefix, nor with a plain forced include: any header that includes QCoro's `concepts_p.h` (`namespace QCoro::concepts { using namespace std; }`) makes the library's `std::erase` beat the application's own more specialised `erase`. This is [#188](https://github.com/rysana-os/ftlc/issues/188) and still fails on released 0.5.5. The file gets `--no-prefix`.
- Wall-time versions of section 1 on a loaded machine could not be subtracted; hence instructions.
- A prefix must end at top level. A source that defines what the prefix has already instantiated differently is the Clang caveat of section 2.
- The resident process keeps the environment and the working directory of the build that started it. The socket's name covers the working directory, the options, the compiler and `SOURCE_DATE_EPOCH`; other variables that change a compile, such as `CPATH`, are not covered [R]. One request at a time; two builds starting a snapshot at once were not tried [N].
- Whoever can connect to the socket makes the process write objects at paths they name; the socket is mode 0600 [R].
- Without `fork()` the design does not carry over: on Windows the analysed state would have to be serialised, or shared between threads with every table a continuation writes made copy-on-write [E].

## 9. Not done

- The two fixes named in section 5 (the prefix's part of the dependency record written once; the opt-out file compiled beside the others), and children that skip the whole-unit passes.
- Resident link state, file watching, an incremental link: section 6 is an estimate.
- Other Qt modules through the prototype (section 1 has the estimate; QtCore is measured).
- The scenarios with `prefix2.h` and without the resident process on a quiet machine.

## 10. How to repeat

`<qt>` is the folder that holds the Qt sources, the application and `scratch/`; the scripts name it so. Every compiler run goes through `scripts/fk.py`: the sandbox of `../fork/scripts/box.sh`, one memory-capped cgroup, results in `raw/fk-<name>.json` and `.txt`.

- Compiler: source of `fk4`, `patch -p1 < prefix-snapshot.patch`, then the fork's `docs/build.md` (3 s). For sections 5 to 7 also `patch -p1 < test-switches.patch`.
- Section 1: `scripts/emulation/run.sh <name> python3 split.py <compiler> <outdir> 24 <prefix|prefix2|plain|with>`, then `ic_table.py`; Qt modules: `qtsplit.py`.
- Section 3: `scripts/final.sh` (its parts: `app.sh`, `shot.sh`, `tests.sh`, `inbox/t3.sh`, `inbox/t4.sh`, `inbox/qtcore.py`).
- Sections 4 to 7: `scripts/qrun.sh <tree> <prefix header or -> <jobs> <cpus> <tag> [--prefix-server]` runs `inbox/edits.sh` (clean build if the tree is new, then the edits) and copies the results to `raw/edits/ed-<tree>-<tag>/`; `scripts/qtable.py <tree>-<tag>` prints the table, `scripts/gaps.py <count file>` the fork, compile and reap times. With `EDITS=scripts/edits3.sh FT=<compiler>` the compiler is the one with the test switches.

Raw data: `raw/edits/ed-q*` are the quiet-machine runs (`qme0` alone, `qms1` resident snapshot; `-j24`, `-j4`), `ed-x3*` the runs with test switches (`first`: heavy files first; `lap`, `lap2`: driver lap times; `t`: fork and reap times; `quickexit`), `ed-me*` and `ed-ms*` the first runs under load (`me0` alone, `me1`/`me2` snapshot per build with `prefix.h`/`prefix2.h`, `ms1`/`ms2` resident; `0me0`, `0ms1` without `SOURCE_DATE_EPOCH`; `-b` without the two JSON files). `raw/edits-table.txt` is the table of the first runs. `raw/count-*.txt` and `raw/fk-qtcore.txt`: QtCore. `raw/fk-x1` to `fk-x3`: page faults per mark in an empty child. `raw/emulation/`: section 1 and the `-O0` runs.

Licence: the two patches change the fork's source, which is MIT like ftlc. Everything else here is under this repository's MIT licence.
