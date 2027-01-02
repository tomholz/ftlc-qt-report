# Build the Qt Widgets program yourself

The report's "Widgets program" measurements come from one ftlc command: 664 C++ files and 144 object files, with Qt 6.12.1 as source.
This folder makes that command from a plain checkout of Qt's `qtbase`, runs it with a compiler you choose, runs the program and
prints the time per phase and the peak memory.

**This kit follows the latest ftlc release we measured: 0.6.3.** ftlc releases come several a day and none is long-term, so since
2026-12-29 we keep patches for one release only. The patches and instructions for 0.4.28 to 0.5.4 are in the tag
[`with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases/kit); they contain the first version of
our fix for #119, which rejects valid programs ([`../update/0.5.5/fix119/`](../update/0.5.5/fix119/README.md)). Those for 0.5.5 are
in the tag [`with-0.5.5`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.5/kit), those for 0.5.6 in
[`with-0.5.6`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.6/kit), those for 0.5.7 in
[`with-0.5.7`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.7/kit), those for 0.5.9 in
[`with-0.5.9`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.9/kit), those for 0.5.10 in
[`with-0.5.10`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.10/kit), those for 0.6.1 in
[`with-0.6.1`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.6.1/kit). None of them is maintained.

## You need
- Linux x86-64 (the options include `-march=haswell`: AVX2). About 10 GB of free memory and 1 GB of disk.
- Python 3.8 or later, g++ and `ar` with C++17, `patch`, bash. **No CMake, no Qt, no network** once the inputs are there.
- the released ftlc 0.6.3 binary and its source
- `git clone --depth 1 -b v6.12.1 https://code.qt.io/qt/qtbase.git`

Tested with g++ 16.2.1, Python 3.15.3, GNU patch 2.8.1, Linux 7.3 only.

## Commands
```sh
./build_compilers.sh <ftlc source> <ftlc binary> compilers            # 15 s: makes sixfix and baseline
./build_widgets.py --ftlc <ftlc binary>                     --qtbase qtbase --work w   # released 0.6.3: 3 errors
./build_widgets.py --ftlc compilers/sixfix/build/ftlc       --qtbase qtbase --work w
./build_widgets.py --ftlc compilers/baseline/build/ftlc     --qtbase qtbase --work w
```
The first run in a new `--work` folder also prepares Qt's generated files (10 s on 24 CPUs, about 1.5 minutes of CPU time).
Your ftlc source and `qtbase` are only read. For a compiler of your own, pass it as `--ftlc`.
The full compiler output and the exact command are kept in `w/widgets-<name>.log` and `w/widgets-<name>.cmd.json`; run the command from `w/build`.

For numbers comparable with the report add `--wrap "taskset -c 0-7"` (on our CPU these are the 8 fast cores). `--jobs` is
`FTLC_JOBS`, default 6. The ftlc cache is off (`FTLC_NOCACHE=1`). Other `FTLC_*` variables reach the compiler.

To limit memory: `--wrap "systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7"`.

## The compilers
`build_compilers.sh` copies the released source, applies patches from `patches/` and builds:

| Name | Patches | What it is |
|---|---|---|
| `sixfix` | `widgets-fixes-0.6.3.patch` | the four fixes this program needs on 0.6.3 (the name is from 0.4.28, which needed six): #1670, #1671, #1672 and #1999 |
| `baseline` | `baseline-0.6.3.patch` | all our correctness fixes: what the report calls "baseline" |
| `everything` | `baseline` + `everything-on-baseline-0.6.3.patch` | every speed and memory change on top; all are off until their environment variables are set |

There is no `scanfix` any more: since 0.5.7 ftlc has the one-line fix for the slow loop of 0.5.5 and 0.5.6 (#1089) itself.

To switch the changes of `everything` on:
```sh
export FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 \
  FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1
```
`FTLC_LAZYALL=3` leaves out unused function bodies, so errors in them are not reported; `2` keeps them.
This is the line we measured with. Since 0.5.7 `FTLC_X_ARMS` and `FTLC_LATE_WIDE` do nothing, because the release has those two
changes itself, like `FTLC_FAST_ACCESS`, `FTLC_FAST_COAWAIT` and `FTLC_AUTO_MEMO` since 0.5.3.

**Known faults**, described in [`../update/0.5.9/`](../update/0.5.9/README.md#known-limits) and [`../update/0.5.7/`](../update/0.5.7/README.md#known-limits):
- The `baseline` rejects 2 of 9,877 generated valid programs that the released compiler builds (`redefinition`).
- `FTLC_HDRMEMO` saves less than on 0.5.6: a header read that holds an unnamed namespace is not shared since 0.5.7, and
  since 0.5.8 neither is one with a lambda or local class in a `static` function. For Qt one word in one header gives most of the second loss back
  ([how](../update/0.5.9/README.md#one-word-in-qt)); `--qt-fewer-rereads` applies it and a few more like it.
- With `FTLC_LAZYALL`, a template in a header can see a function that only another file declares, and some programs that GCC rejects are accepted.
- With the switches on, `everything` rejects more generated programs than the baseline and does not stop on a few of them, taking memory without end
  ([`../update/0.5.5/fix119/`](../update/0.5.5/fix119/README.md)).

**Optional, faster:** `--qt-fewer-rereads` also applies `patches/qtbase-6.12.1-fewer-rereads.patch`, 20 lines in six headers that ftlc then reads once instead of once per file
([what and why](../update/0.5.10/README.md#fewer-re-reads-six-qt-headers)). It needs a `--work` folder of its own; the script refuses to mix the two.

## What you should see
Our machine: Intel Core Ultra 7 270K Plus, 30 GB, CPUs 0-7, 12 GB cap, one build at a time, 2027-01-02, two runs each unless the table says otherwise.

| Compiler | Result | Wall, s | Peak, GiB |
|---|---|---|---|
| released 0.6.3 | exit 1, 3 errors | 38.0 / 35.0 | 5.77 / 5.82 |
| `sixfix` (one run) | runs, output as expected | 47.2 | 7.04 |
| `baseline` | runs, output as expected | 52.5 / 51.0 | 6.74 / 6.71 |
| `everything`, switches on | runs, output as expected | 19.3 / 19.0 | 6.43 / 6.44 |
| `baseline`, `--qt-fewer-rereads` | runs, output as expected | 44.4 / 44.3 | 6.16 / 6.17 |
| `everything`, switches on, `--qt-fewer-rereads` | runs, output as expected | 12.8 / 12.9 | 4.84 / 4.81 |

The compilers were built from the patches here with the released 0.6.3 binary ([`../update/0.6.3/`](../update/0.6.3/README.md)).

The program must print these two lines and exit with 0. It also writes a warning about a missing font folder to stderr.
```
label 1
color #223344
```

**Compare times only between runs made close together, and look at the page faults, which the script prints.** On 0.4.28 the same
build took 32 s on one day and 36 to 38 s on another, with page faults going from 1.7 to 3.2 million and system time rising with them.
ftlc asks for huge pages (`support.cpp`, `madvise`); after days of use Linux probably had fewer free ones to give. The times above are from a machine that had been running for a day and a half.
A few hours after its restart the baseline took 47 to 49 s with 0.5 to 0.6 million page faults instead of 1.7 to 2.1 million ([more](../update/0.6.3/README.md#why-the-times-are-higher)); after 11 days without a restart the same kind of build took 62 to 65 s with the baseline and 30 s with everything on, with 3 to 4 million page faults ([more](../update/0.6.1/README.md#why-the-times-are-lower)).

## Earlier releases (history)
Measured with the kit as it was then, same machine, two runs where two numbers are given. The patches behind these rows are in the tags named at the top.

| Release | Released compiler | `sixfix` | `baseline` | `everything`, switches on |
|---|---|---|---|---|
| 0.4.28 (in a sandbox without network, `transcript.txt`) | 283 errors, 33.2 s, 7.52 GiB | 39.2 / 37.8 s, 7.76 GiB | 38.2 / 36.5 s, 6.15 / 6.17 GiB | 14.0 / 13.8 s, 4.14 / 4.13 GiB |
| 0.5.0 | 403 errors, 49.7 s, 8.39 GiB | 53.9 / 53.3 s, 8.85 / 8.81 GiB | 53.7 / 54.8 s, 6.45 / 6.47 GiB | 12.0 / 12.3 s, 3.79 GiB |
| 0.5.2 (one run) | 403 errors | 53.2 s, 8.85 GiB | 56.5 s, 6.48 GiB | 12.0 s, 3.77 GiB |
| 0.5.3 (other builds running) | 403 errors | 54.2 s, 8.84 GiB | 59.8 / 57.4 s, 6.44 / 6.47 GiB | 13.3 / 12.4 s, 3.79 / 3.77 GiB |
| 0.5.4 | 403 errors, 47.5 / 49.5 s, 8.38 GiB | 61.0 / 55.8 s, 8.85 / 8.83 GiB | 59.1 / 53.5 s, 6.47 / 6.46 GiB | 12.7 / 12.6 s, 3.79 / 3.78 GiB |
| 0.5.6 (with the loop fix `scanfix` 55.2 / 55.3 s, 6.53 / 6.54 GiB) | 402 errors, 78.8 / 79.4 s, 8.48 / 8.48 GiB | 82.4 / 85.1 s, 8.89 / 8.90 GiB | 82.9 / 82.8 s, 6.53 / 6.54 GiB | 13.5 / 13.2 s, 3.74 / 3.74 GiB |
| 0.5.7 (small compiler jobs running) | 3 errors, 55.6 / 52.8 s, 6.39 / 6.40 GiB | 60.5 / 54.5 s, 6.49 / 6.50 GiB | 58.1 / 57.2 s, 6.21 / 6.22 GiB | 19.3 / 20.0 s, 5.01 / 5.02 GiB |
| 0.5.9 | 3 errors, 48.0 / 47.4 s, 5.58 / 5.60 GiB | 71.0 / 63.5 s, 6.98 / 6.99 GiB | 68.5 / 69.8 s, 6.70 / 6.69 GiB | 30.6 / 32.1 s, 6.39 / 6.42 GiB |
| 0.6.1 (a few hours after a restart of the machine) | 3 errors, 33.9 / 31.6 s, 5.83 / 5.85 GiB | 46.5 s, 7.03 GiB (one run) | 49.0 / 47.5 s, 6.73 / 6.74 GiB | 18.2 / 18.5 s, 6.48 / 6.48 GiB |
| 0.5.5 (first version of the #119 fix; with the loop fix `scanfix` 53.5 / 55.4 s) | 459 errors, 78.8 / 77.2 s, 8.34 / 8.30 GiB | 90.0 / 84.6 s, 8.89 / 8.90 GiB | 82.6 / 84.4 s, 6.52 / 6.50 GiB | 12.6 / 12.6 s, 3.81 / 3.79 GiB |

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
- **The whole application** (`github.com/smallcatlabs/acquisition-qt`: 993 source files, 1,153 objects, 14.8 GiB with the 0.5.9 `baseline`). It also needs
  QtNetwork, QtSql with SQLite, the image, TLS and Wayland plugins and QtNetworkAuth; OpenSSL 3.5.10 (patched), libwayland 1.26.0, libxkbcommon 1.13.1; and
  spdlog, semver, sentry-native, glaze, QCoro, QXlsx and qdarkstyle. We have not packaged this.
- The 19 QtCore test programs.
- Other platforms, a real window (only `offscreen`), and fonts: no font is found, so no text is drawn.
- The runtime cache of the released ftlc binary: the compilers made here do not have it.
- The program is a weak test of correctness: two printed lines.

## Licences
| What | Licence |
|---|---|
| `patches/qtbase-6.12.1-ftlc.patch`, `patches/qtbase-6.12.1-fewer-rereads.patch` | that of each changed file. Qt: LGPL-3.0, GPL-2.0, GPL-3.0 or commercial (`q*` files), one BSD-3-Clause file. Third-party code in it (HarfBuzz, FreeType, PCRE2, forkfd): see `src/3rdparty/*/` in `qtbase` |
| `data/generated` | made by Qt's build system from Qt's sources, so Qt's terms as above. The headers with a licence line say LGPL-3.0, GPL-2.0, GPL-3.0 or commercial; the `_init.cpp` files in `.qt/rcc` say BSD-3-Clause or commercial. Shipped because making them needs CMake (or `uic`, which needs a g++ build of QtCore) |
| `shim/third-party/xkbcommon` | libxkbcommon 1.13.1, unchanged headers, MIT and similar (`LICENSE` there). Shipped because QtGui includes them and they are often not installed. The library is not needed |
| the ftlc patches | changes to ftlc, which is MIT |
| `build_widgets.py`, `build_compilers.sh`, `hello.cpp`, `shim/shim.h`, `data/manifest.json` | written for this report: MIT, see `../LICENSE` |
