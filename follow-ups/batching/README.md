# Batching Qt's sources and trimming Qt's features

In scripts and raw files `<qt>` stands for our working folder. Labels: **[M]** measured here, **[R]** read in the source, not run, **[E]** estimated, **[N]** not checked.
Machine: 24 threads, 30 GB, x64 Linux, shared with other work. It was up to 19% slower than when the published columns were measured, so every comparison below was measured again on the same day. Two runs are given as `first / second`. Every run of the fork, and of programs it built, was in `forkbuild/box.sh` (no network).

## Answers

**1. Batching: yes, a multiple, and it needs no compiler change.** Joining Qt's own sources into ordinary unity files of 16 takes the fork's clean build of the whole application from 25.0-27.9 s (four runs) to **14.0 / 14.3 s, 1.9 times as fast** [M]. Our one-command compiler took 34.7-37.5 s the same day, so it is 2.5 times as fast as that. The Widgets program goes from 12.6-13.7 s to 5.1 / 4.8 s, 2.6 times as fast.

- Memory goes from 3.8 to 6.6 GiB at 24 jobs. Groups of 8 with 12 jobs need only 3.0 GiB, less than unbatched, and take 16.3 / 16.0 s.
- Edits of the application cost what they cost before. An edit of a Qt source costs about 0.05-0.3 s more, because its group is rebuilt.
- The fork used is `fk4`, the one in the published report (the author's code with our nine small fixes).
- We also built batching into the compiler. It is no faster in practice, needs about 870 lines of patches and uses more memory, so it is not recommended.

**2. Trimming: 1.1 times on the application, not a multiple [M].** Switching off 49 unused features removes 71 of 993 sources and 9% of the lines. That saves 12% unbatched, 11% with our one-command compiler and 2-9% on top of unity files. On Widgets it saves 14-24%.

**Recommendation: use unity files of 8 or 16; do not trim.** Trimming means keeping a private Qt configuration for a second or less.

## Checked afterwards [M]

A second pass over this work, after the measurements below:

- The tables match the raw files (`scripts/table.py` prints them from `raw/`); the four test logs say 189 of 189 programs, 3,424 checks.
- **The headline, built again** with the published fork `fk4`, in alternation (`raw/fk-a-Vchk-*`):

  | Application, 24 jobs | Clean build | CPU | Memory |
  |---|---|---|---|
  | Fork, unbatched | 25.2 / 24.9 s | 425 / 421 s | 3.7 / 3.8 GiB |
  | Unity files of 16 | 14.2 / 14.1 s | 184 / 184 s | 6.5 / 6.5 GiB |

  The program of the first unity build was started without network: its first window is the same picture file as the baseline's.
- **The two files that fail inside a unity file are compiler bugs, checked with our own baseline compilers** (upstream plus correctness fixes, no fork):
  - `'hash' is not a class template` (group with `qstandarditemmodel.cpp`) is [#404](https://github.com/rysana-os/ftlc/issues/404): the 0.5.2 baseline gives the same error on that unity file, the 0.5.3 baseline compiles it. 0.5.3 repairs #404.
  - `no matching constructor ... QFlagsStorage<QSsl::SslOption>` (`qsslconfiguration.cpp` after `qlocalsocket_unix.cpp`) is still there with the 0.5.2 and the 0.5.3 baseline. Reduced afterwards and filed as [#958](https://github.com/rysana-os/ftlc/issues/958): after `using namespace Qt::StringLiterals;` (an inline namespace of `Qt`) a call finds only `Qt`'s `operator|`, not the global one for `QSsl`'s flags. Nine lines without Qt in `repro-958/`: prints 2 instead of 0 on 0.4.28 to 0.5.3.
- The picture files of all unity and in-compiler builds named under "Checks" are byte for byte the baseline's.

## Every configuration of the application

993 sources and 1,153 objects at `-O3`. Fork times are the objects step (about 4.5 s, never batched here) plus the main command. Our one-command rows reuse ready-made objects, whose cost is not in the time, as in the published report. Memory is the sum of all processes for the fork and the peak of the one process for ours. CPU counts both steps. "Edit" is a rebuild after changing `json_readers.cpp`, the heaviest application file; "Qt edit" after changing `qabstractitemview.cpp`.

| Configuration | Jobs | Clean build | CPU | Memory | Edit | Qt edit |
|---|---:|---:|---:|---:|---:|---:|
| One command, everything on (`l4`), run A | 24 | 36.3 / 34.7 s | 88 / 83 s | 9.7 GiB | full build | full build |
| the same, run T | 24 | 37.5 / 36.0 s | 90 / 85 s | 9.7 GiB | full build | full build |
| Fork, unbatched, run A | 24 | 26.8 / 27.9 s | 531 / 553 s | 3.9 / 3.8 GiB | 1.1 s | 0.7 s |
| the same, run T | 24 | 25.9 / 25.0 s | 518 / 500 s | 3.8 / 3.9 GiB | | |
| Fork, unbatched | 12 | 26.8 / 27.0 s | 290 / 292 s | 2.4 / 2.4 GiB | | |
| **Unity files of 8** | 24 | 15.8 / 14.9 s | 305 / 292 s | 5.6 / 5.7 GiB | 1.1 s | 0.9 s |
| **Unity files of 8** | 12 | 16.3 / 16.0 s | 172 / 171 s | **3.0 / 3.0 GiB** | | |
| **Unity files of 16** | 24 | **14.0 / 14.3 s** | 265 / 268 s | 6.5 / 6.7 GiB | 1.0 s | 0.9 s |
| **Unity files of 16** | 12 | 15.4 / 15.3 s | 162 / 162 s | 4.0 / 4.0 GiB | | |
| Unity files of 32 | 24 | 13.7 / 13.7 s | 245 / 246 s | 6.6 / 6.6 GiB | | |
| In the compiler, groups of 8 | 24 | 16.3 / 16.3 s | 320 / 317 s | 6.7 / 6.8 GiB | | |
| In the compiler, groups of 16 | 24 | 14.3 / 14.2 s | 294 / 282 s | 8.1 / 8.1 GiB | 1.0 s | 1.3 s |
| the same, ordered by file size only | 24 | 15.5 / 15.2 s | 287 / 281 s | 7.5 / 7.4 GiB | | |
| In the compiler, groups of 16 | 12 | 16.6 / 14.9 s | 181 / 166 s | 4.6 / 4.5 GiB | | |
| In the compiler, groups of 32 | 24 | 13.9 / 13.3 s | 278 / 270 s | 8.9 / 8.8 GiB | 1.0 s | 1.7 s |
| the same, ordered by file size only | 24 | 15.0 / 15.0 s | 274 / 271 s | 8.6 / 8.4 GiB | | |
| In the compiler, 24 equal groups | 24 | 13.9 / 13.3 s | 279 / 270 s | 11.1 / 11.0 GiB | | |
| In the compiler, 40 equal groups | 24 | 14.1 / 13.8 s | 290 / 276 s | 8.3 / 8.2 GiB | | |
| In the compiler, 40 equal groups | 12 | 15.1 / 14.6 s | 169 / 164 s | 4.2 / 4.3 GiB | | |
| **Trimmed**, one command | 24 | 33.2 / 32.5 s | 82 / 80 s | 9.0 GiB | | |
| **Trimmed**, fork unbatched | 24 | 22.9 / 21.9 s | 447 / 432 s | 3.6 / 3.7 GiB | | |
| **Trimmed**, unity files of 8 | 24 | 14.1 / 14.0 s | 266 / 268 s | 5.0 / 5.0 GiB | | |
| **Trimmed**, unity files of 16 | 24 | 14.2 / 13.5 s | 256 / 250 s | 6.1 / 6.3 GiB | | |
| **Trimmed**, in the compiler, groups of 32 | 24 | 12.4 / 12.6 s | 252 / 254 s | 8.2 / 8.2 GiB | | |

- Compare the trimmed one-command and unbatched rows with run T, which alternated with them. The untrimmed partner of the last row took 13.8 / 13.8 s in the same series.
- The "in the compiler" rows order the work by seconds measured in an earlier build unless the row says otherwise. Unity files need no such list.
- Batching the C++ objects as well (patch 4, groups of 8) cuts CPU by about 20 s and the build by 0.2-0.7 s: 13.2 / 13.1 s against 13.8 / 13.8 s.

## Widgets program

664 sources; the 144 objects were made before and are not timed. Every program printed `label 1` and `color #223344`.

| Configuration | Jobs | Clean build | CPU | Memory |
|---|---:|---:|---:|---:|
| One command, everything on | 24 | 11.6 / 11.6 s | 41 / 42 s | 4.4 / 4.5 GiB |
| Fork, unbatched | 24 | 13.7 / 12.9 s, 13.3 / 12.6 s | 273-296 s | 3.5-3.6 GiB |
| Fork, unbatched | 12 | 13.5 / 12.9 s | 154 / 147 s | 2.0 / 2.0 GiB |
| Unity files of 4 (one run) | 24 | 6.8 s | 143 s | 4.4 GiB |
| **Unity files of 8** | 24 | 5.7 / 5.4 s | 113 / 109 s | 5.5 / 5.3 GiB |
| **Unity files of 16** | 24 | **5.1 / 4.8 s** | 94 / 90 s | 6.2 / 6.3 GiB |
| In the compiler, groups of 4 | 24 | 7.7 / 7.5 s | 168 / 164 s | 4.7 / 4.9 GiB |
| groups of 8 | 24 | 6.2 / 6.2 s | 133 / 132 s | 6.2 / 6.1 GiB |
| groups of 16 | 24 | 5.5 / 5.5 s | 111 / 110 s | 6.9 / 6.8 GiB |
| groups of 32 | 24 | 5.8 / 5.7 s | 88 / 87 s | 7.3 / 7.4 GiB |
| 24 equal groups | 24 | 5.5 / 5.3 s | 95 / 91 s | 7.9 / 8.0 GiB |
| groups of 8 | 12 | 6.1 / 6.1 s | 69 / 69 s | 3.3 / 3.2 GiB |
| groups of 16 | 12 | 5.6 / 5.7 s | 61 / 63 s | 4.4 / 4.3 GiB |
| groups of 32 | 12 | 5.1 / 5.5 s | 56 / 59 s | 5.4 / 5.5 GiB |
| 24 equal groups | 12 | 5.5 / 5.9 s | 56 / 60 s | 5.1 / 5.0 GiB |
| **Trimmed**, one command | 24 | 10.1 / 9.9 s | 36 / 36 s | 4.0 / 4.0 GiB |
| **Trimmed**, fork unbatched | 24 | 10.0 / 9.8 s | 218 / 214 s | 3.6 / 3.6 GiB |
| **Trimmed**, in the compiler, groups of 32 | 24 | 4.8 / 4.8 s | 68 / 67 s | 6.5 / 6.5 GiB |

Unity files on the trimmed Widgets program were not measured [N].

## Rebuild after an edit of the application, 24 jobs [M]

| Edit | Unbatched | Unity 8 | Unity 16 | In the compiler, 16 | In the compiler, 32 |
|---|---:|---:|---:|---:|---:|
| nothing (`main.cpp` uses `__TIME__`) | 0.38 / 0.37 s | 0.35 / 0.35 | 0.33 / 0.35 | 0.37 / 0.35 | 0.36 / 0.35 |
| `ui/fieldvalidity.cpp` | 0.47 / 0.47 | 0.45 / 0.46 | 0.45 / 0.46 | 0.44 / 0.45 | 0.45 / 0.46 |
| `ui/mainwindow.cpp` | 0.66 / 0.64 | 0.63 / 0.63 | 0.63 / 0.62 | 0.63 / 0.62 | 0.64 / 0.63 |
| `util/json_readers.cpp` | 1.17 / 1.08 | 1.11 / 1.05 | 1.13 / 1.04 | 1.16 / 1.04 | 1.12 / 1.04 |
| `poe/types/item.h` (66 rebuilt) | 3.65 / 3.75 | 3.69 / 3.60 | 3.68 / 3.68 | 3.52 / 3.49 | 3.45 / 3.47 |
| Qt: `qabstractitemview.cpp` | 0.68 | 0.88 | 0.95 | 1.29 | 1.70 |
| Qt: `qdatetime.cpp` | 0.71 / 0.47 | 0.89 / 0.46 | 0.98 / 0.53 | 1.32 / 0.61 | 1.80 / 0.93 |
| Qt: `qnetworkaccessmanager.cpp` | 0.50 / 0.47 | 0.57 / 0.54 | 0.62 / 0.59 | 0.73 / 0.70 | 1.04 / 0.95 |

- The first run of each edit also rebuilds the file edited before it, which had just been put back. For `qabstractitemview.cpp` that was `item.h` (3.6-4.3 s), so only its second run is shown.
- The one-command compiler does a full build for each.
- An edit of a central Qt header was not run [N].

## How the batching works

**(a) Unity files, recommended.** `scripts/unity.py` writes files that `#include` 8 or 16 Qt sources each. It never groups the application's files, third-party code, or what Qt lists as `NO_UNITY_BUILD` or `NO_UNITY_BUILD_SOURCES`. Of the application's 993 sources, 726 end up in 94 files of 8 or 49 of 16.

What broke, application and Widgets [M]:

| Group size | Unity files with an error | Fix |
|---|---|---|
| 8 | none, trimmed or not | - |
| 16 | 1 (application): `qsslconfiguration.cpp`, "no matching constructor ... `QFlagsStorage`" | leave that file alone |
| 32 | the same; `qstandarditemmodel.cpp`'s group, "'hash' is not a class template"; trimmed only: `qaccessiblewidgets.cpp`, "`operator+` is ambiguous" | leave the first two alone; the third was not fixed |

The first two are probably compiler bugs, not faults in Qt. g++ reports neither message for the same unity files. It does stop on other lines, because these options are made for ftlc, so this is not proven. Upstream 0.5.1 has the first one too: a file that includes `qlocalsocket_unix.cpp` and then `qsslconfiguration.cpp` shows it. Neither was reduced or reported.

**(b) Several files per worker with a shared parser.** Each file keeps its own `static` functions and macros, so Qt's lists are not needed. It took these patches (`patches/`, in order on `fk4`):

| Patch | What | Lines added |
|---|---|---:|
| `1-batch-option` | `--batch=<file>`: each line names the sources that go into one object | 70 |
| `2-several-files-fixes` | our 0.5.0 correctness fixes for several files in one parser | 391 |
| `3-header-memo` | our header memo (`FTLC_HDRMEMO=0` switches it off) | 412 |
| `4-batch-objects` | optional: the same for the separate C++ objects | 9 |

Patch 1 alone gained only 12% (Widgets, groups of 8, one run). Groups of 32 cut parsing from 101 to 34 CPU seconds, but reading headers grew from 20 to 72, because the fork records again for each file which headers it shares. With the memo that is 8.

## Trimming

- **What is off:** `scripts/trim-list` (49 names; Qt switches off their dependents itself). Largest: graphics view, wizard, dock widgets, MDI, calendar, colour and font dialogs, undo, PDF, Markdown and ODF.
- **How it was found:** features with no use in the application's and libraries' sources were switched off, then everything was compiled. The final list compiled without errors.
- **How it was built:** a new Qt configure in its own folder. A control configure with nothing switched off gave feature headers identical to the existing build's.
- **Qt defect found:** with `draganddrop` off, the Wayland plugin does not compile (Qt 6.12.1): `qwaylanddnd_p.h` and `qwaylanddatadevice.cpp` include `qplatformdrag.h` without a check. The feature stayed on.
- **Accessibility** stayed on. Qt calls a build without it "unsupported", and the application itself does not compile without it (`buyoutpanel.cpp` calls `setAccessibleDescription`).

## Checks [M]

| Build | Test programs | First window |
|---|---|---|
| Unity files of 8 | 189 of 189, 3,424 checks | identical to the baseline's |
| Unity files of 16 | 189 of 189, 3,424 checks | identical |
| In the compiler, groups of 16 | 189 of 189, 3,424 checks | identical |
| In the compiler, groups of 32, trimmed | 189 of 189, 3,424 checks | identical (24 equal groups) |
| Trimmed, unity files of 16 | not run [N] | identical |

"Identical" means the same picture, byte for byte, in an isolated start.

## Risks

- **A unity file can change what code means**: a macro, `using` line or `static` function of one source is visible in the next. Usually that is a compile error; a silent change is possible. None was seen, but only through the tests above. Qt keeps its exclusion lists for this reason.
- Larger groups clash more: none at 8, one at 16, two or three at 32. That is why 8 is the careful choice.
- **Trimming** can remove something used only in a rarely opened path. A direct use fails to compile, but a use by name at run time does not. The tests do not cover every dialog [N].
- Both must be checked again with each Qt update.
- (b) only: patch 2 was merged by hand (14 conflicts), so it is less tested than `fk4`.

## What a user would have to do

- **Batching:** run `scripts/unity.py 16 <folder> <list of sources> <new list> 'qsslconfiguration\.cpp|qstandarditemmodel\.cpp'` and give the compiler the new list. No other option changes. With 8 the last argument can go. Run it again when Qt changes. The script has this machine's Qt path in it (line `QT=`). Qt's own CMake switch `QT_UNITY_BUILD` does the same job for a CMake build, with 32 files to a group by default; it was not tried [N].
- **Trimming:** pass each name in `scripts/trim-list` to Qt's configure as `-DFEATURE_<name>=OFF`.

## Against our earlier reports

- [`../fork/`](../fork/README.md) says the header memo cannot help across processes. True, but inside a group it does.
- The published 23.5 s clean build of the fork was 25-28 s today. The machine was busier, so today's ratios are sound but today's seconds are not comparable with the published ones.

## Files

- `scripts/`: `groups.py` (makes groups), `a.py` / `w.py` (one build of the application / Widgets), `sweep-*.sh`, `warm.py`, `configure-trim.sh`, `generate-trim.py`, `trim-commands.py`, `trim-widgets.py`, `unity.py` and `unity-app.py` (unity files), `check-unity.sh`, `table.py` (all results from `raw/`).
- Not published: the compilers, the unity files (`scripts/unity.py` makes them), the trimmed Qt configuration and the built programs.
