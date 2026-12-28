# All changes together on the whole application: final measurements and checks

Words used here. **Stock** is the released 0.4.28. **Correctness fixes** are our repairs without which 0.4.28 cannot compile Qt ([`../blockers/`](../blockers/README.md)). **Baseline** is stock plus those fixes, with two corrections of our own (section 1). **Earlier "fixed" compiler** is stock plus the same fixes before those corrections; most other chapters call it "fixed" or "baseline" and were measured with it. **Numbers 04 to 14** are patches in [`../patches/series/`](../patches/README.md). **The two glaze patches** (named after the JSON library where we met the cost) are the auto-variable memo and the pack-element patch, `../reproducers/2-auto-variable-template/`. **The three memory prototypes** are in [`../memory/`](../memory/README.md). **Widgets** is a Qt Widgets hello world, 664 C++ files plus 144 precompiled objects.

## Result
Whole application: 993 C and C++ files plus 1,153 precompiled objects, one command, `-O3`. Two runs each (`a / b`), all measured.

| | wall, s | read, s | analyse, s | optimise + generate, s | peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| **baseline**: 0.4.28 + correctness fixes | 104.1 / 105.1 | 18.3 / 18.5 | 71.5 / 71.9 | 10.8 / 11.0 | 18.41 / 18.39 | 835 / 835 |
| + speed changes 04-13 | 54.7 / 54.7 | 5.9 / 6.2 | 34.4 / 34.3 | 10.9 / 11.0 | 17.26 / 17.26 | 584 / 584 |
| + delayed function bodies (14) | 48.7 / 46.5 | 6.6 / 6.9 | 28.1 / 26.4 | 10.8 / 10.4 | 16.04 / 16.03 | 508 / 508 |
| + co_await repair and two glaze patches | 42.1 / 40.8 | 6.5 / 5.9 | 21.9 / 21.7 | 10.5 / 10.5 | 15.08 / 15.10 | 440 / 440 |
| + three memory prototypes = **everything on** | **36.2 / 34.9** | 6.3 / 5.5 | 20.5 / 20.4 | 6.6 / 6.5 | **10.54 / 10.52** | 409 / 409 |
| the same, back end at level 0 (less optimised program) | 30.5 / 30.1 | 6.1 / 5.6 | 20.1 / 20.4 | 1.6 / 1.6 | 10.19 / 10.15 | 231 / 231 |
| **everything on except delayed bodies** | **41.2 / 41.4** | 5.7 / 6.6 | 25.5 / 25.3 | 6.7 / 6.8 | **11.12 / 11.07** | 445 / 445 |
| *for reference: our earlier "fixed" compiler (one run)* | 124.3 | 18.7 | 90.9 | 10.9 | 18.40 | 1211 |

- **Everything on: 2.9 times faster (105 to 36 s) and 43% less memory (18.4 to 10.5 GiB).** The programs pass every check we have (section 3).
- **Without delayed bodies, which hide errors in unused functions: 2.5 times faster (105 to 41 s), 11.1 GiB.** That set passes the same checks.
- **Our earlier numbers overstated the "before".** 20 s and 31% of the instructions of the earlier "fixed" compiler came from our own fix for #203, not from ftlc. Do not compare with its 124 s (or the 121 s quoted elsewhere).
- No combination failed a check, so there was nothing to bisect.

Lowering (1.0 to 1.5 s) and writing (1.0 to 1.3 s) are left out here; all columns are in `raw/tables.md`.

## 1. What was compared
**Baseline.** Stock 0.4.28 cannot compile Qt, so the baseline is stock plus our correctness fixes with the #190 correction, and with patch 07 always on. Patch 07 only removes a slow clean-up that our own #203 fix added, so leaving it out would credit us for repairing our own cost.

- We did not reduce the correctness fixes to the smallest set for the application; that set is not known. The baseline is all of them.
- Is there another cost of our own left in the baseline? On the Widgets program a compiler with only the six fixes it needs takes 335 x 10^9 instructions and 7.77 GiB; the baseline takes 328 and 6.19 (one run of the first, its time was taken under load). So no extra cost shows there, and **our fixes already save 1.6 GiB that the tables do not count**. For the whole application this is not checked.
- With all switches off, the combined compiler makes the baseline's program and costs the same: 836 x 10^9 instructions, 18.44 GiB.

**Patches, order, and the one conflict:** `patches/ORDER.md`. All in one file each: `patches/baseline-0.4.28.patch`, `patches/everything-on-baseline.patch`, `patches/pack-element-on-everything.patch`.

**Switches** (`scripts/sw.sh`):

| Step | Environment |
|---|---|
| 04-13 | `FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_SIG=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=2` |
| delayed bodies | `FTLC_LAZYALL=3` in place of 2 |
| co_await repair | `FTLC_FAST_COAWAIT=1` |
| glaze patches | `FTLC_AUTO_MEMO=1`, and the second compiler, which has the pack-element patch (no switch) |
| memory prototypes | `FTLC_MEM_ARMS=1` (thunk sharing) `FTLC_MEM_LOWER=1` (free trees while lowering) `FTLC_MEM_INIT=1` (drop initialiser nodes) |
| level 0 | `FTLC_X_LEVEL=0` |

**Conditions.** Intel Core Ultra 7 270K Plus, 24 cores, 30 GB usable, Linux 7.3. Whole application: all 24 CPUs, 12 back-end threads, cap 19,500 MB without swap (never reached). Widgets: CPUs 0-7, 6 threads, cap 8 GB. No ftlc cache.
**Every time reported in this file comes from a run started after 23:26 on 2026-12-27**, one build at a time, no other compiler running, load below 3 before each start. Earlier runs overlapped another job; they are kept in `raw/*-under-load/` and marked. Instructions are user-mode only.
All compilers were built from source by released 0.4.28 without the precompiled runtime cache that the released binary carries.

## 2. More measurements

### Each new change alone over the baseline, whole application (one run each)
The baseline needs 104.1, 105.1 and 106.2 s (the last with all switches off), so a difference under about 2 s means nothing.

| Alone | wall, s | analyse, s | peak, GiB | 10^9 instructions | Reading |
|---|---|---|---|---|---|
| baseline, all switches off | 106.2 | 72.3 | 18.44 | 836 | |
| co_await repair | **89.4** | 56.4 | 18.45 | 838 | 16 s for about 15 lines. The instruction count does not show it: the cost is moving memory |
| auto-variable memo | 99.5 | 66.8 | 17.78 | 740 | 5 to 6 s, 0.6 GiB |
| pack element | 104.9 | 72.0 | 18.14 | 827 | no time, 0.3 GiB |
| both glaze patches | 101.1 | 66.9 | 17.47 | 730 | 5 s of analysis, 0.9 GiB |
| thunk sharing | 97.1 | 68.0 | **15.18** | 801 | 3.2 GiB, 8 s (4 s of it in the back end), program 8% smaller |
| free trees while lowering | 107.4 | 72.5 | 16.08 | 839 | 2.3 GiB, costs 1 s in lowering |
| drop initialiser nodes | 105.2 | 71.9 | 17.81 | 837 | 0.6 GiB |

Everything on except thunk sharing (one run): 42.9 s, 13.69 GiB. So thunk sharing is still worth 7 s and 3.2 GiB when all else is on.
Patches 04 to 13 were not measured one by one on the application; for Widgets see [`../patches/`](../patches/README.md).

### Widgets program (808 inputs)

| | wall, s | read, s | analyse, s | optimise + generate, s | peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| baseline | 32.2 / 31.7 | 5.6 / 5.2 | 22.1 / 22.2 | 3.6 / 3.6 | 6.18 / 6.19 | 328 / 328 |
| + 04-13 | 15.0 / 14.9 | 1.3 / 1.2 | 9.9 / 9.8 | 3.1 / 3.3 | 5.45 / 5.44 | 178 / 178 |
| + delayed bodies | 12.4 / 12.1 | 1.2 / 1.2 | 7.7 / 7.4 | 2.9 / 3.0 | 4.77 / 4.76 | 158 / 158 |
| + co_await, glaze patches | 12.2 / 12.1 | 1.2 / 1.2 | 7.5 / 7.4 | 2.9 / 2.9 | 4.76 / 4.75 | 158 / 158 |
| + memory prototypes = everything on | 12.2 / 12.1 | 1.2 / 1.2 | 7.4 / 7.2 | 3.1 / 3.0 | 4.15 / 4.15 | 158 / 158 |
| the same, level 0 | 9.3 / 9.2 | 1.2 / 1.2 | 7.1 / 7.1 | 0.4 / 0.4 | 3.86 / 3.85 | 88 / 88 |
| everything on except delayed bodies (one run) | 15.2 | 1.3 | 9.7 | 3.2 | 4.54 | 178 |
| earlier "fixed" compiler (one run) | 33.3 | 5.2 | 23.8 | 3.7 | 6.19 | 362 |

The co_await and glaze changes do nothing here: the program file is byte-identical with and without them.

### Process size after each phase, whole application, first run (MB = MiB)

| | read | analysed | tokens freed | lowered | trees freed | optimised |
|---|---|---|---|---|---|---|
| baseline | 3285 | 16138 | 14061 | **18824** | 9113 | 15110 |
| everything on | 2445 | **10227** | 8797 | 9589 | 5587 | 10160 |
| everything on except delayed bodies | 2458 | **11156** | 9724 | 10231 | 5917 | 10623 |

With everything on, the end of analysis and the back end are equally high. To go lower, both must fall.

## 3. What was verified

| Check | baseline | everything on | everything on except delayed bodies | thunk sharing alone |
|---|---|---|---|---|
| 19 QtCore tests print what the g++ builds print | 19 | 19 | 19 | 19 |
| Widgets program prints what the baseline's prints | - | yes | yes | yes |
| The application's own tests: programs / checks | 189 of 189 / 3424 | 189 of 189 / 3424 | 189 of 189 / 3424 | 189 of 189 / 3424 |
| The application starts and still runs after 10 s | yes | yes | yes | yes |
| Its log is the same apart from times | - | yes | yes | yes |
| Picture of its first window (hidden desktop) | shown | identical file | identical file | identical file |
| 23 small multi-file programs for delayed bodies, against g++ | 23 (a) | 23 (a) | not run | not run |
| 1,000 generated programs for the #190 correction, against g++ | 0 wrong | 0 wrong | not run | not run |

(a) 20 print the same; in 3 the same lines come in another order, with the baseline too.

- **No network.** The application and its tests ran only in a network namespace with nothing but loopback, with an empty home (`iso.sh` and `shot.sh` in [`../verify/`](../verify/README.md)). So the application was checked only up to its login window ("Host ... not found"). Anything after login is covered only by its tests.
- The test runner is built without Qt's TLS plugin and OpenSSL (the application itself has both), so HTTPS was **not** checked.
- For the QtCore tests the helper object files were made separately for each switch set. The precompiled objects of the application, its test runner and Widgets are the same files for every compiler, made earlier with an older patched ftlc.
- Programs of the steps in between (04-13 only, + delayed bodies, + co_await and glaze) and of level 0: the Widgets program was run and prints the same; the application was only built, **not run**.
- Program files of the application against the baseline's (`raw/app-programs.txt`): co_await repair, pack element, freeing trees, dropping initialiser nodes and all switches off give the same program except for 3 or 4 bytes (two builds of one compiler differ in 2 to 4: the embedded build time). The auto-variable memo gives a file of the same size with about 69,500 different bytes; we did not trace why. Thunk sharing changes the program by design.
- **Not run:** ftlc's own tests (not in the release), other targets, debug builds.

## 4. The same files with GCC
GCC 16.2.1, the options of our GCC builds of Qt, QtNetworkAuth and the application. Of the 993 source files, 991 have a counterpart that GCC compiles; two network files have none in the GCC build logs (`raw/gcc-cost.txt`).

| | wall, 24 jobs | job seconds | CPU seconds |
|---|---|---|---|
| GCC, 991 files, from the logs of the earlier builds | 78 s (*estimated*: jobs packed on 24 CPUs) | 1863 | - |
| GCC, the same 991 files compiled again now, two runs | **84.1 / 85.3 s** | 2015 / 2045 | 1996 / 2006 |
| ftlc baseline, whole build | 104.1 / 105.1 s | - | 184 / 184 |
| ftlc, everything on, whole build | 36.2 / 34.9 s | - | 91 / 90 |

**How good the match is.** The source files match, the work does not quite:
- GCC's row has no linking and leaves out the 1,153 objects; ftlc's rows include both. This favours GCC.
- GCC used `-O2` for 328 files and `-O3` for 663, with hardening options for Qt; ftlc used `-O3`. Each has its own standard library headers.

**Per source line** (968,000 lines in the 993 files, headers not counted): GCC 2.1 ms of CPU, ftlc baseline 0.19 ms, ftlc with everything on 0.09 ms. That is 11 and 22 times less than GCC.
GCC reads 124.7 million lines after preprocessing, because every file reads its headers again.

**Per build, what a user waits for:**

| | GCC, Qt already built | ftlc baseline | ftlc, everything on |
|---|---|---|---|
| clean build of the application | 72 s (b) | 105 s | 36 s |
| one `.cpp` changed | 4 s (b) | 105 s | 36 s |
| widely used header changed | 58 s (b) | 105 s | 36 s |

(b) Earlier measurements from our notes, not repeated; no raw output is published for them. GCC users also pay once for building Qt.

So ftlc does far less work per line, but does all of it every time and mostly on one thread. With everything on it wins every case except the small change.

## 5. What this changes in the other chapters
Each of them now starts with a note that repeats what concerns it.

- [`../profile/`](../profile/README.md): `scratch_release` (5.5% of analysis for Widgets, 21.8% for the application) is our code, not ftlc's. All shares of its "baseline" are therefore too low for everything else.
- The same file could not say how much the co_await repair saves in time. It is 16 s of 105 alone.
- [`../reproducers/`](../reproducers/README.md) estimated up to 5.9 s from the glaze patches. Measured: about 5 s, all from the auto-variable memo.
- [`../memory/`](../memory/README.md): the application had not been run with the memory prototypes. It now has, with the results above. Its best peak of 11.20 GiB is now 10.5, because of the glaze patches.

## 6. Open points
- What is left with everything on: 20.5 of 35.5 s is analysis on one thread, and reading still takes 6 s (1.2 s in Widgets). The reason for the 6 s was not looked at.
- Before adopting thunk sharing: test calling conventions that Qt does not use.

## Files
`scripts/`: `mktrees.sh`, `build.sh` (compilers), `sw.sh` (switch sets), `run.sh` (one measured build), `sum.py`, `table.py` (tables), `core.sh`, `verify.sh`, `start.sh`, `traps.sh` (checks), `gcc_cost.py`, `gcc_same_files.py` (GCC).
`raw/`: `app`, `widgets` (measured builds), `*-under-load` (do not use the times), `core`, `tests`, `start`, `tables.md`, `traps.txt`, `fuzz190.txt`, `widgets-output.txt`, `app-programs.txt`, `gcc-*.txt`. In the raw logs `<qt>` stands for our working folder. The scripts name a folder `work/` (compilers and built programs), which is not published. The four pictures `raw/start/*.png` show the login window.
