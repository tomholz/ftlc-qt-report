# Building Qt 6 with ftlc: what works, what it costs, and what cuts it

[ftlc](https://github.com/rysana-os/ftlc) compiles a whole program in one command. This repository measures that on a large workload, a Qt 6 desktop
application built together with Qt itself, and offers patches, reproducers and a kit to repeat it. It is written for ftlc's maintainers and for anyone who wants to build Qt with ftlc.

**Measured with ftlc 0.6.3 (x64-linux) on 2027-01-02.** Releases come often; only the latest one we measured is kept up to date here.
Numbers for earlier releases, and the original 0.4.28 report that [#870](https://github.com/rysana-os/ftlc/issues/870) cites, are in [`history/`](history/README.md).

## Where things stand

- **Released ftlc does not build Qt yet, but it is close.** A Qt Widgets hello world stops with 3 errors. With four small fixes it builds and runs.
- **With our correctness fixes the whole application builds and passes its tests:** 993 source files in 106 to 112 s with a 14.8 GiB peak.
- **With our speed and memory changes on top** it takes 44 to 50 s and 12.9 GiB.
- **With 20 changed lines in six Qt headers as well** it takes **32 s and 10.4 GiB**.
- **These times are higher than the ones this page had for 0.6.1, but ftlc did not get slower:** 0.6.1 lost as much in the same session, most likely because the machine had been running longer ([below](#what-it-costs)). 0.6.3 changes nothing for these builds.
- **Every edit costs a full build.** That is the largest difference from the usual way of working with GCC ([below](#compared-with-gcc)).

The patches are evidence and a starting point, not merge-ready code: ftlc's releases do not ship its own test suite, so they have not been run on it.

## Try it

[`kit/`](kit/README.md) builds the Widgets program from a plain checkout of Qt's `qtbase` 6.12.1. It needs Linux x86-64, Python, g++, `patch` and about 10 GB of free memory; no CMake and no installed Qt.

```sh
cd kit
./build_compilers.sh <ftlc 0.6.3 source> <ftlc 0.6.3 binary> compilers
./build_widgets.py --ftlc compilers/baseline/build/ftlc --qtbase <qtbase> --work w
```

[`kit/README.md`](kit/README.md) has the other compilers, the switches of "everything on" and the output to expect.

## What Qt needs from ftlc

These four faults stop the Widgets program. Each needs its own fix, and all four issues were open on 2027-01-02. The fixes are in [`update/0.6.3/patches/`](update/0.6.3/patches/).

| Issue | Two C++ files in one command, and ... |
|---|---|
| [#1670](https://github.com/rysana-os/ftlc/issues/1670) | a member function in a header cannot call a function of an unnamed namespace from another header |
| [#1671](https://github.com/rysana-os/ftlc/issues/1671) | a `static` function of a header cannot be passed to a template by name |
| [#1672](https://github.com/rysana-os/ftlc/issues/1672) | a function template named like a library one (`erase`, `swap`, ...) is a `redefinition` |
| [#1999](https://github.com/rysana-os/ftlc/issues/1999) | an inline function whose definition does not repeat `inline` is a `multiple definition` |

`ftlc-cuda`, the second compiler that comes with ftlc since 0.6.0, accepts our examples of the first three, but it does not build Qt either ([details](update/0.6.3/README.md#ftlc-cuda)).

The application also uses the other correctness fixes in our baseline patch. We have not tried it with the four alone.
Qt itself needs changes too, nearly all to avoid ftlc faults or clashes between files of one program: 113 files, in [`kit/patches/qtbase-6.12.1-ftlc.patch`](kit/patches/).

## What it costs

- **Baseline:** 0.6.3 plus our correctness fixes.
- **Everything on:** the baseline plus our speed and memory changes, switched on.
- **Fewer re-reads:** also with the optional Qt patch described below.

| | Whole application | Widgets program |
|---|---|---|
| Released 0.6.3 | not run | 3 errors |
| Baseline | 111.5 / 106.3 s, 14.8 GiB | 52.5 / 51.0 s, 6.7 GiB |
| Baseline, fewer re-reads | 93.2 / 93.1 s, 14.3 GiB | 44.4 / 44.3 s, 6.2 GiB |
| Everything on | 50.1 / 44.4 s, 12.9 GiB | 19.3 / 19.0 s, 6.4 GiB |
| **Everything on, fewer re-reads** | **32.2 / 31.7 s, 10.4 GiB** | **12.8 / 12.9 s, 4.8 GiB** |

Details, phases and raw output: [`update/0.6.3/`](update/0.6.3/README.md).

**Compare times only between runs made close together;** peak memory and instruction counts repeat well. After a restart Linux has more huge pages to give, which ftlc asks for. 0.6.1 on the application took 89 s with the baseline
and 38 to 41 s with everything on a few hours after a restart, and 105 to 107 s and 45 to 51 s a day and a half later, beside 0.6.3 ([more](update/0.6.3/README.md#why-the-times-are-higher)). Expect the slower times on a machine that has been running for days.

- **Where the time goes:** reading and analysing the C++, on one thread. Together they are about 90% of the application's baseline build and 85% of the build with everything on. The optimizer and code generator take 9 and 5 s.
- **Where the memory goes:** the baseline peaks once everything is lowered, with everything on at the end of analysis.
- **Why headers matter so much:** ftlc can read a header once and share it between files, unless the header holds something each file must have for itself, such as an unnamed namespace or a lambda in a `static` function. Then it is read again for every file that includes it.

### Six Qt headers

A few widely used Qt headers have such per-file parts without needing them. Removing them from six headers is the last step in the table. The largest single
gain is one word: `static` on the template `toIntegral` in `qbytearrayalgorithms.h`.
The patch is optional, `build_widgets.py --qt-fewer-rereads`, and has not been proposed to Qt. [What it changes, and one tempting edit that is wrong](update/0.5.10/README.md#fewer-re-reads-six-qt-headers).

### Open issues about cost

All were open on 2027-01-02. Not all of them show in the Qt builds.

| Issue | What is slow |
|---|---|
| [#493](https://github.com/rysana-os/ftlc/issues/493) | the time for one `a + b` grows with the number of `operator+` declared anywhere |
| [#868](https://github.com/rysana-os/ftlc/issues/868), [#890](https://github.com/rysana-os/ftlc/issues/890) | one `static` function declaration makes every file read a header again |
| [#391](https://github.com/rysana-os/ftlc/issues/391), [#866](https://github.com/rysana-os/ftlc/issues/866) | dispatchers for virtual calls and function pointers are updated after every file |
| [#675](https://github.com/rysana-os/ftlc/issues/675) | with `--cache`, a rebuild after a one-line edit takes about as long as a cold build |
| [#393](https://github.com/rysana-os/ftlc/issues/393), [#865](https://github.com/rysana-os/ftlc/issues/865), [#1661](https://github.com/rysana-os/ftlc/issues/1661), [#1683](https://github.com/rysana-os/ftlc/issues/1683) | macro tests of nested headers, `__type_pack_element`, and comparisons and tables of `std::vector` iterators: faster than linear growth |

## Compared with GCC

What a user waits for, on the same machine. GCC users build Qt once, so its column starts with Qt already built. It was measured on 2026-12-28 and not repeated; the ftlc column is everything on with fewer re-reads, a day and a half after a restart of the machine (29 s a few hours after it, with 0.6.1).

| | GCC 16.2.1, Qt already built | ftlc 0.6.3, patched |
|---|---|---|
| Clean build of the application | 72 s | 32 s, Qt included |
| One `.cpp` changed | 4 s | 32 s |
| A widely used header changed | 58 s | 32 s |

ftlc does far less work in total: about 75 CPU seconds here, against about 2,000 for GCC on the same 991 source files, Qt's included and without linking.

**Faster rebuilds** need something other than one command for everything. [`follow-ups/`](follow-ups/README.md) has experiments from 2026-12-28 and 29 on earlier releases: the fork
[`pakompom/ftlc`](https://github.com/pakompom/ftlc), which compiles files separately, rebuilt the application in about a second after an edit, and in 14 s from clean with Qt's files grouped. Plugins and a resident compiler were no better.

## How the results were checked

With the baseline and with everything on, each with and without the six-header patch unless noted:

- The application's own **189 test programs** pass (3,424 checks).
- **The Widgets program** prints what it should.
- **19 QtCore test programs** print what their GCC builds print (without the six-header patch only).
- **The application starts** and its first window is the same picture as on 0.5.11.

Limits: nothing past the login window was exercised, HTTPS was not tested, and only x86-64 Linux was used. The baseline still rejects a few valid generated programs that the release builds
([known limits](update/0.5.9/README.md#known-limits)); everything on rejects more, and hides errors in functions the program never uses.
Everything ran without network access ([`verify/`](verify/README.md)).

## The workload

- **The application:** [acquisition-qt](https://github.com/smallcatlabs/acquisition-qt) at commit `50b9e87`, a Qt Widgets program, with Qt 6.12.1, QtNetworkAuth, OpenSSL and its libraries,
  at `-O3`: 993 C and C++ files and 1,153 precompiled ftlc objects. We have not packaged this build.
- **The Widgets program:** a hello world with the parts of Qt it needs, 664 C++ files and 144 objects. This is what the kit builds.
- **Machine:** Intel Core Ultra 7 270K Plus, 24 cores, 30 GB of usable memory, Linux 7.3. The application ran on 24 CPUs, the Widgets program on 8.

## What is in this repository

| Folder | Contents |
|---|---|
| [`kit/`](kit/README.md) | build the Widgets program yourself: scripts, and the patches for ftlc 0.6.3 and Qt |
| [`update/0.6.3/`](update/0.6.3/README.md) | the measurements and checks behind this page |
| [`update/`](update/README.md) | how to repeat all this on a new ftlc release, and the pages of the releases since 0.5.0 |
| [`follow-ups/`](follow-ups/README.md) | separate compilation, plugins, a resident compiler, grouping Qt's sources, shared header reading |
| [`verify/`](verify/README.md) | running programs without network and comparing results |
| [`history/`](history/README.md) | earlier releases side by side, and the original 0.4.28 report with its chapters: `final/`, `memory/`, `profile/`, `patches/`, `blockers/`, `reproducers/`, `issues/` |

[`MANIFEST.md`](MANIFEST.md) lists every folder with sizes.

## Licence

What was written for this repository is under the MIT licence in [`LICENSE`](LICENSE). The patches to ftlc's source are changes to ftlc, which is MIT too. Other people's work keeps its own terms:

- patches to Qt's source (`kit/patches/qtbase-6.12.1-*.patch`, `blockers/raw/qtbase-working-tree.patch`, the Qt patches in `follow-ups/plugins/proto/`) and `kit/data/generated` follow Qt's licences and those of the libraries it bundles;
- `kit/shim/third-party/xkbcommon` has its own licence file.

[`kit/README.md`](kit/README.md#licences) has the details.
