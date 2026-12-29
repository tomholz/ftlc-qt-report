# Build the Qt Widgets program yourself

The report's "Widgets program" measurements come from one ftlc command: 664 C++ files and 144 object files, with Qt 6.12.1 as source.
This folder makes that command from a plain checkout of Qt's `qtbase`, runs it with a compiler you choose, runs the program and
prints the time per phase and the peak memory.

## You need
- Linux x86-64 (the options include `-march=haswell`: AVX2). About 9 GB of free memory and 1 GB of disk.
- Python 3.8 or later, g++ and `ar` with C++17, `patch`, bash. **No CMake, no Qt, no network** once the inputs are there.
- the released ftlc 0.4.28 binary and its source (or those of 0.5.0 to 0.5.5: see "With ftlc 0.5.0" and "With ftlc 0.5.4 and 0.5.5" below)
- `git clone --depth 1 -b v6.12.1 https://code.qt.io/qt/qtbase.git`

Tested with g++ 16.2.1, Python 3.15.3, GNU patch 2.8.1, Linux 7.3 only.

## Commands
```sh
./build_compilers.sh <ftlc source> <ftlc binary> compilers            # 5 s: makes sixfix and baseline
./build_widgets.py --ftlc <ftlc binary>                     --qtbase qtbase --work w   # released: 283 errors
./build_widgets.py --ftlc compilers/sixfix/build/ftlc       --qtbase qtbase --work w
./build_widgets.py --ftlc compilers/baseline/build/ftlc     --qtbase qtbase --work w
```
The first run in a new `--work` folder also prepares Qt's generated files (10 s on 24 CPUs, about 1.5 minutes of CPU time).
Your ftlc source and `qtbase` are only read. For a compiler of your own, pass it as `--ftlc`.
The full compiler output and the exact command are kept in `w/widgets-<name>.log` and `w/widgets-<name>.cmd.json`; run the command from `w/build`.

For numbers comparable with the report add `--wrap "taskset -c 0-7"` (on our CPU these are the 8 fast cores). `--jobs` is
`FTLC_JOBS`, default 6. The ftlc cache is off (`FTLC_NOCACHE=1`). Other `FTLC_*` variables reach the compiler.

To limit memory: `--wrap "systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 taskset -c 0-7"`.

## What you should see
Measured with this kit from scratch in a sandbox without network that hid all our other files (`transcript.txt`), two runs each.
Intel Core Ultra 7 270K Plus, 30 GB, CPUs 0-7, one build at a time.

| Compiler | Result | Wall, s | Peak, GiB | Program, bytes |
|---|---|---|---|---|
| released 0.4.28 (one run) | exit 1, 283 errors | 33.2 | 7.52 | none |
| `sixfix` | runs, output as expected | 39.2 / 37.8 | 7.76 / 7.76 | 32,751,872 |
| `baseline` | runs, output as expected | 38.2 / 36.5 | 6.15 / 6.17 | 33,009,920 |
| `everything`, switches on (below) | runs, output as expected | 14.0 / 13.8 | 4.14 / 4.13 | 31,934,080 |

The program must print these two lines and exit with 0. It also writes a warning about a missing font folder to stderr.
```
label 1
color #223344
```

**The report has 32 s for `baseline`; here it took 36 to 38 s. The kit is not the cause.** Run in turn on the same day, our original build took
36.3 / 35.9 s and the kit 35.3 / 35.7 s, with the same peak (6.17 GiB) and a program of the same size. The original command, repeated, still gives the byte-identical program.
What changed is the state of the machine: page faults went from 1.7 million (32 s) to 2.6 (36 s) and 3.2 (38 s), and system time rose by 4 to 6 s with them. ftlc asks for huge pages
(`support.cpp`, `madvise`); after days of use Linux probably had fewer free ones to give (estimated, not proven). So compare times only between runs made close together, and look at the page faults, which the script prints.

## The third compiler
`build_compilers.sh <source> <binary> compilers everything` applies all our speed and memory changes on top of `baseline`. They are off by default. To switch them on:
```sh
export FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_SIG=1 FTLC_FAST_LINK=1 \
  FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1
```
`FTLC_LAZYALL=3` leaves out unused function bodies, so errors in them are not reported; `2` keeps them.
Known fault of this compiler: a source file of 0 bytes together with a C object file stops it with `FTLC_TAIL: an empty file`,
even when that variable is not set. Released, `sixfix` and `baseline` do not have it.

**Known fault of all three compilers for 0.4.28, 0.5.0 and 0.5.3:** the first version of our fix for #119 rejects valid programs that
the released compilers accept. The 0.5.5 patches carry a corrected version, which is better and not complete
([`../update/0.5.5/fix119/`](../update/0.5.5/fix119/README.md)). The checks here do not show the fault.

## With ftlc 0.5.0
`build_compilers.sh` reads the version from the source's `src/version.h` and takes the patches for it: 0.5.0 and 0.5.1 use `patches/*-0.5.0.patch`; 0.5.2 uses `baseline-0.5.2.patch` and `six-fixes-0.5.2.patch`, which leave out the fixes for #169 and #211 that 0.5.2 has itself (so `sixfix` is five fixes there). The commands are the same.
In the switch list leave out `FTLC_FAST_SIG=1`: 0.5.0 does that itself and the patch is gone. The fault with the 0-byte source file is not in the 0.5.0 `everything` compiler.

Measured on 2026-12-28 with these scripts on our machine, CPUs 0-7, 12 GB cap, two runs each (not repeated in the sandbox; the work folder was prepared by an earlier run):

| Compiler | Result | Wall, s | Peak, GiB | Program, bytes |
|---|---|---|---|---|
| released 0.5.0 (one run) | exit 1, 403 errors | 49.7 | 8.39 | none |
| `sixfix` | runs, output as expected | 53.9 / 53.3 | 8.85 / 8.81 | 32,814,976 |
| `baseline` | runs, output as expected | 53.7 / 54.8 | 6.45 / 6.47 | 33,081,280 |
| `everything`, switches on | runs, output as expected | 12.0 / 12.3 | 3.79 / 3.79 | 31,978,752 |

The `baseline` and `everything` compilers built this way are byte for byte the ones measured in [`../update/0.5.0/`](../update/0.5.0/README.md).

With 0.5.2, one run each on the same day: released 403 errors; `sixfix` 53.2 s, 8.85 GiB; `baseline` 56.5 s, 6.48 GiB; `everything` with the switches 12.0 s, 3.77 GiB; all three programs print the two lines. With 0.5.1 only `everything` was run: 12.1 s, 3.79 GiB.

With 0.5.3 (other builds running): released 403 errors; `sixfix` 54.2 s, 8.84 GiB; `baseline` 59.8 / 57.4 s, 6.44 / 6.47 GiB; `everything` with the switches 13.3 / 12.4 s, 3.79 / 3.77 GiB; all three programs print the two lines. 0.5.3 uses the 0.5.2 patches for `sixfix` and `baseline` and `everything-on-baseline-0.5.3.patch`, which leaves out the four speed changes 0.5.3 has itself.

## With ftlc 0.5.4 and 0.5.5
0.5.4 uses the 0.5.3 patches. 0.5.5 rewrote much of the code they change and repairs many of the issues itself, so it has its own three patches:
`widgets-fixes-0.5.5.patch` (`sixfix`: five fixes there, two of them for bugs that are new in 0.5.5, #1040 and #1082), `baseline-0.5.5.patch` and
`everything-on-baseline-0.5.5.patch`. The commands and the switch list are the same as for 0.5.0.

0.5.5 also has a new loop that makes the baseline about 30 s slower on this program (#1089). `build_compilers.sh <source> <binary> compilers scanfix`
makes the baseline with the one-line fix `read-line-scan-0.5.5.patch` added; the `everything` patch contains that line already.

Measured on 2026-12-29 with these scripts on our machine, CPUs 0-7, 12 GB cap, two runs each. Small jobs were running beside them, so some times are a few seconds higher
than in the quiet session of [`../update/0.5.5/`](../update/0.5.5/README.md):

| Compiler | Result | Wall, s | Peak, GiB |
|---|---|---|---|
| released 0.5.5 | exit 1, 459 errors | 78.8 / 77.2 | 8.34 / 8.30 |
| 0.5.5 `sixfix` | runs, output as expected | 90.0 / 84.6 | 8.89 / 8.90 |
| 0.5.5 `baseline` | runs, output as expected | 82.6 / 84.4 | 6.52 / 6.50 |
| 0.5.5 `scanfix` | runs, output as expected | 53.5 / 55.4 | 6.51 / 6.50 |
| 0.5.5 `everything`, switches on | runs, output as expected | 12.6 / 12.6 | 3.81 / 3.79 |
| released 0.5.4 | exit 1, 403 errors | 47.5 / 49.5 | 8.38 / 8.38 |
| 0.5.4 `sixfix` | runs, output as expected | 61.0 / 55.8 | 8.85 / 8.83 |
| 0.5.4 `baseline` | runs, output as expected | 59.1 / 53.5 | 6.47 / 6.46 |
| 0.5.4 `everything`, switches on | runs, output as expected | 12.7 / 12.6 | 3.79 / 3.78 |

These rows were measured with the first version of our fix for #119. Since 2026-12-29 the three 0.5.5 patches carry the corrected one
([`../update/0.5.5/fix119/`](../update/0.5.5/fix119/README.md)). With it, one run each, other work on the machine for part of the time:
`sixfix` 92.4 s and 8.87 GiB, `baseline` 88.9 s and 6.48 GiB, `scanfix` 58.3 s and 6.51 GiB, `everything` with the switches on 13.5 s and
3.79 GiB; all four run with the expected output. The compilers built from the current patches are byte for byte the ones checked there.

## How it works
1. **Qt's sources.** `src`, `mkspecs` and `cmake` are copied and `patches/qtbase-6.12.1-ftlc.patch` is applied: 113 files, +588 -240 lines,
   nearly all to avoid ftlc bugs or clashes between files of one program. `shim/shim.h` is included before every file.
2. **Host tools.** g++ builds Qt's `syncqt` (header forwarding) and `moc` from that copy.
3. **Generated files.** `syncqt` makes the forwarding headers and `moc` makes 316 files. `build_widgets.py` itself does the work of Qt's `rcc`
   (images, 6 files) and of the CMake script that packs the MIME database, because `rcc` would need a full g++ build of QtCore.
   28 small files that only CMake or `uic` can make are shipped in `data/generated`.
4. **144 object files**, made by the compiler under test in about 1 s: 81 C files (zlib 10, PCRE2 24, FreeType 30, libpng 14, Qt 3) and HarfBuzz's 63 C++ files.
   They are separate because ftlc takes one set of options per command and these need others. An ftlc object file is not machine code: their code is still
   generated in the measured command.
5. **The measured command:** `hello.cpp`, then QtWidgets, QtGui, QtCore and the offscreen platform plugin (order matters), then the objects.
   10 of the 664 files are compiled through a two-line wrapper that defines `QT_USE_QSTRINGBUILDER`.

`data/manifest.json` has all file lists and options. It was exported from the CMake build and the command used for the report.
CMake configured that build with ftlc 0.4.24 as the compiler, so the feature headers describe what ftlc's C library offers.

**Compared with our own build:** 2,202 generated files are the same apart from folder names. The rest differ in form only: the MIME database (gzip by Python),
the zlib forwarding headers (a comment), and the resource files (layout; the names, flags and contents were read back and are equal).

## Not covered
- **The whole application** (`github.com/smallcatlabs/acquisition-qt`: 993 source files, 1,153 objects, 18.4 GiB with `baseline`). It also needs
  QtNetwork, QtSql with SQLite, the image, TLS and Wayland plugins and QtNetworkAuth; OpenSSL 3.5.10 (patched), libwayland 1.26.0, libxkbcommon 1.13.1; and
  spdlog, semver, sentry-native, glaze, QCoro, QXlsx and qdarkstyle. We have not packaged this.
- The 19 QtCore test programs.
- Other platforms, a real window (only `offscreen`), and fonts: no font is found, so no text is drawn.
- The runtime cache of the released ftlc binary: the compilers made here do not have it.
- The program is a weak test of correctness: two printed lines.

## Licences
| What | Licence |
|---|---|
| `patches/qtbase-6.12.1-ftlc.patch` | that of each changed file. Qt: LGPL-3.0, GPL-2.0, GPL-3.0 or commercial (`q*` files), one BSD-3-Clause file. Third-party code in it (HarfBuzz, FreeType, PCRE2, forkfd): see `src/3rdparty/*/` in `qtbase` |
| `data/generated` | made by Qt's build system from Qt's sources, so Qt's terms as above. The headers with a licence line say LGPL-3.0, GPL-2.0, GPL-3.0 or commercial; the `_init.cpp` files in `.qt/rcc` say BSD-3-Clause or commercial. Shipped because making them needs CMake (or `uic`, which needs a g++ build of QtCore) |
| `shim/third-party/xkbcommon` | libxkbcommon 1.13.1, unchanged headers, MIT and similar (`LICENSE` there). Shipped because QtGui includes them and they are often not installed. The library is not needed |
| the ftlc patches | changes to ftlc, which is MIT |
| `build_widgets.py`, `build_compilers.sh`, `hello.cpp`, `shim/shim.h`, `data/manifest.json` | written for this report: MIT, see `../LICENSE` |
