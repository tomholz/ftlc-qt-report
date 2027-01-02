# Contents of this repository

File counts include subfolders. Sizes are sums of file sizes (1 MB = 1,000,000 bytes). `MANIFEST.md` itself is not counted.

| Folder | Files | Size | Contents |
|---|---:|---:|---|
| **`(top)`** | 2 | 12.1 kB | `README.md`, `LICENSE`, `MANIFEST.md` |
| **`history`** | 2 | 23.5 kB | Earlier releases side by side; the original 0.4.28 report, which was the front page until 2026-12-31 |
| **`final`** | 118 | 8.37 MB | All changes together: result table, savings per change, checks, GCC comparison, combined patches |
| `final/patches/` | 7 | 0.33 MB | |
| `final/raw/` | 98 | 8.00 MB | |
| `final/scripts/` | 12 | 19.2 kB | |
| **`memory`** | 74 | 0.83 MB | Memory by phase and kind of object; the three memory prototypes |
| `memory/patches/` | 2 | 41.8 kB | |
| `memory/raw/` | 62 | 0.75 MB | |
| `memory/scripts/` | 9 | 26.6 kB | |
| **`profile`** | 70 | 1.29 MB | Sampling profiles before and after; the `co_await` finding |
| `profile/raw/` | 46 | 1.21 MB | |
| `profile/repro/` | 3 | 3.3 kB | |
| `profile/scripts/` | 20 | 41.1 kB | |
| **`patches`** | 313 | 0.80 MB | The 17-patch series, standalone patches, their measurements and safety checks |
| `patches/gens/` | 11 | 7.6 kB | |
| `patches/optional/` | 1 | 4.0 kB | |
| `patches/raw/` | 189 | 0.25 MB | |
| `patches/series/` | 34 | 0.31 MB | |
| `patches/small/` | 37 | 13.8 kB | |
| `patches/standalone/` | 10 | 0.12 MB | |
| `patches/tools/` | 30 | 67.6 kB | |
| **`blockers`** | 203 | 1.49 MB | What released ftlc needs to compile Qt; one patch per issue; our Qt-side changes; the #190 regression |
| `blockers/patches/` | 23 | 60.9 kB | |
| `blockers/raw/` | 120 | 1.35 MB | |
| `blockers/repros/` | 35 | 9.5 kB | |
| `blockers/scripts/` | 24 | 47.7 kB | |
| **`reproducers`** | 33 | 0.16 MB | Generators that show each cost without Qt |
| `reproducers/1-repeated-headers/` | 1 | 5.4 kB | |
| `reproducers/2-auto-variable-template/` | 6 | 7.3 kB | |
| `reproducers/3-peak-memory/` | 1 | 2.4 kB | |
| `reproducers/4-dispatchers/` | 1 | 3.0 kB | |
| `reproducers/extra/` | 16 | 2.5 kB | |
| `reproducers/raw/` | 4 | 0.11 MB | |
| **`issues`** | 52 | 85.9 kB | Issue drafts 73 to 86 with reproducers and reference patches |
| `issues/raw/` | 4 | 9.7 kB | |
| `issues/repro-73/` | 2 | 2.1 kB | |
| `issues/repro-74/` | 3 | 3.0 kB | |
| `issues/repro-75/` | 2 | 2.1 kB | |
| `issues/repro-76/` | 2 | 1.4 kB | |
| `issues/repro-77/` | 1 | 0.9 kB | |
| `issues/repro-78/` | 1 | 0.7 kB | |
| `issues/repro-79/` | 2 | 1.0 kB | |
| `issues/repro-80/` | 2 | 1.7 kB | |
| `issues/repro-81/` | 4 | 0.2 kB | |
| `issues/repro-82/` | 3 | 0.4 kB | |
| `issues/repro-83/` | 2 | 0.6 kB | |
| `issues/repro-84/` | 2 | 1.8 kB | |
| `issues/repro-85/` | 1 | 0.5 kB | |
| `issues/repro-86/` | 1 | 0.4 kB | |
| `issues/scripts/` | 5 | 6.8 kB | |
| **`kit`** | 45 | 0.93 MB | Scripts to build the Widgets program from a pristine Qt 6.12.1 checkout with ftlc 0.6.3; transcript of a from-scratch run with 0.4.28 |
| **`update`** | 1306 | 34.45 MB | Re-check script and plan for a new ftlc release; reference output for 0.4.28; the updates for 0.5.0 to 0.6.3 |
| `update/0.5.0/baseline/` | 114 | 4.72 MB | 0.5.0 baseline: patches, scripts, small examples, raw output |
| `update/0.5.0/changes/` | 166 | 9.16 MB | Speed and memory changes on 0.5.0: patches, scripts, small examples, raw output |
| `update/0.5.0/kit-run/` | 8 | 4.9 kB | The kit with the 0.5.0 compilers |
| `update/0.5.0/later-releases/` | 25 | 50.3 kB | 0.5.1, 0.5.2 and 0.5.3: issue examples and the Widgets program |
| `update/0.5.5/` | 330 | 3.47 MB | 0.5.4 and 0.5.5: what changed in our issues, new bugs, patches, measurements, raw output, our re-run; `fix119/`: the correction of our #119 fix with a program generator |
| `update/0.5.6/` | 87 | 2.79 MB | 0.5.6: what changed in our issues, two new bugs, patches, measurements against 0.5.5, scripts, raw output |
| `update/0.5.7/` | 134 | 2.28 MB | 0.5.7: what changed in our issues, five new bugs, patches, measurements against 0.5.6, known limits of our patches, scripts, raw output |
| `update/0.5.9/` | 137 | 2.62 MB | 0.5.8 and 0.5.9: one new bug, patches, measurements against 0.5.7, the cost of one `static` in Qt, scripts, raw output |
| `update/0.5.10/` | 99 | 3.69 MB | 0.5.10: patches carried over, measurements against 0.5.9, checks, scripts, raw output |
| `update/0.6.1/` | 100 | 2.81 MB | 0.6.1: patches carried over, measurements against 0.5.11, `ftlc-cuda` on the Qt faults, checks, scripts, raw output |
| `update/0.6.3/` | 97 | 2.80 MB | 0.6.3: patches carried over without a conflict, measurements against 0.6.1, checks, scripts, raw output |
| **`verify`** | 32 | 46.2 kB | Running without network, comparing results, measuring; the folder layout that local scripts expect |
| `verify/measuring/` | 5 | 3.9 kB | |
| `verify/qtcore-tests/` | 19 | 7.2 kB | |
| **`follow-ups`** | 2920 | 15.37 MB | Six later questions: the fork with separate compilation, plugins, a compiler that stays alive, grouping Qt's sources, reading the shared headers once, and the whole build in five seconds |
| `follow-ups/fork/` | 418 | 4.97 MB | The fork `pakompom/ftlc` on the application and the Widgets program: findings, patches, reproducer, scripts, raw output |
| `follow-ups/plugins/` | 101 | 1.00 MB | Plugins: findings, prototypes, Qt header edits, raw output |
| `follow-ups/warm-image/` | 236 | 2.51 MB | A compile server that keeps the analysed program and forks for each build: findings, patch, scripts, raw output |
| `follow-ups/batching/` | 623 | 0.39 MB | Unity files of Qt's sources with the fork, batching inside the compiler, trimmed Qt features: findings, patches, scripts, raw output |
| `follow-ups/prefix-snapshot/` | 840 | 4.74 MB | A prototype in the fork that parses the shared headers once and forks a process per file: findings, patches, scripts, raw output |
| `follow-ups/five-seconds/` | 701 | 1.75 MB | The whole application in 5 s on 24 cores with one process per source: findings, patches, scripts, plan files, raw output |
| **Total** | **4273** | **56.50 MB** | |

## What was left out

- Compiler binaries, built programs, object files, profiler data, and copies of the source of ftlc, Qt and the g++ library.
- Three dumps of allocation samples of the memory chapter (0.9, 1.6 and 5 MB).
- The stored build commands (`w6.json`, `app-cmd.json`): they work only with our build folders. Raw logs under `final/raw/` show the commands.

No file is larger than 0.5 MB. In all files `<qt>` stands for our working folder and `<home>` for the home folder.
`blockers/raw/qtbase-working-tree.patch` changes Qt's source and falls under Qt's licences.
