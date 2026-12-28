# Can ftlc's plugins make building a Qt program cheaper or simpler?

Part of the [follow-ups](../README.md) to the main report. Measured on 2026-12-28 with ftlc 0.5.0.

**Cheaper: no. Simpler: a little.** No plugin hook in 0.5.0 runs where a Qt build spends its time (reading headers and analysing them). Plugins run after that work, or add to it. Two small plugins do replace build steps (`rcc`; the separate `moc` step for a class of your own), but only in a compiler you build yourself: the released binary has no plugins.

Two other results came out of the work and are worth more than any plugin:

1. **g++ is not needed for Qt's own tools.** Released ftlc 0.5.0 builds `syncqt` (0.1 s) and `moc` (88 files, 4.5 s). With them, the kit prepared the Widgets program while `g++`, `gcc`, `ar` and `ld` were blocked, and all 2,430 generated files are the same as with g++. `moc` needs `inline` added in two places.
2. **Editing Qt's headers halves the build of a compiler without our speed changes:** 54.7 / 52.8 s to 27.0 / 26.6 s, 6.5 to 5.1 GiB. **It gains almost nothing on top of our header memo** (20.2 / 20.5 to 19.7 / 19.8 s). It is a fallback in case ftlc does not take the memo.

Words used here:

- *Widgets program*: the report's test program, 664 C++ files and 144 objects. "Works" means that it prints `label 1` and `color #223344`; nothing else was tested unless stated.
- *Baseline*: ftlc 0.5.0 with our correctness fixes and no speed changes. *Header memo*: baseline plus our change that reuses headers read before. *Everything on*: all our speed and memory changes.
- *Two numbers with a slash*: two runs. All timed Widgets builds ran alone on 8 processors.
- Paths are relative to this folder. **M** measured, **E** estimated, **R** from reading the source only, **N** not checked.

## What a plugin can do in 0.5.0

- Plugins are C++ files compiled into the compiler (`sh plugins/build.sh`, 5.1 s, M). There is no loading at run time (R). The released binary answers that it is "built without plugins" (R).
- A plugin may read any file, start programs, and keep data between source files, because the whole build is one process (M). It cannot see or change the tokens before analysis, and it cannot replace a compiler function (R).

| Hook | Runs | Can do | Limits found |
|---|---|---|---|
| `literal` | while reading | replace a marked literal | |
| `provide` (`__import("file")`) | once per imported file, before analysis | turn a file into declarations | no macros: `#define` is an error (M) |
| `derive` (attribute) | when the marked declaration or its class is complete | add code after it; sees all methods of the class | does not see `public`/`private` or attributes of other members (R) |
| `check`, `emit` | after all analysis | report; write files | not with `-c` (M); see the crash below |

With `--cache`, a second identical run called no hook (M). Files that a plugin opens itself are not tracked, so a change in them can be missed (R).

## Ideas

"Plugin alone?" asks whether it works on 0.5.0 without changing ftlc itself.

| Idea | Plugin alone? | Built | Result | Verdict |
|---|---|---|---|---|
| `__import` as a cheap module or precompiled header | yes, without macros | `proto/import_cost.py`: 400 files using the same 2,000 classes | M: normal header 0.04 s; `__import` in each file 2.55 s; `__import` inside a header 0.03 s. If the header has a `static` declaration: 1.69 s, with `__import` inside it 0.05 s | **No** for Qt: its headers need macros, and a normal reusable header is as fast |
| Drop unused declarations before analysis | no hook | nothing | R: no hook sees the tokens. Our delayed-bodies switch already does most of this | **No** |
| Whole-program report: unused functions, headers that cannot be reused | yes | `proto/unused.cpp`, on the Widgets program | M: 133,542 of 166,911 function bodies are not reachable from `main` (virtual functions and destructors counted as reachable). Costs 70.0 / 66.7 s against 50.5 / 55.9 s for the same compiler with no plugin in use, and 7.1 instead of 6.5 GiB. **The program it builds crashes at start.** Of the unnamed namespaces that stop reuse, it listed 2 | **Diagnosis only**; never keep the program from that run |
| Resources without `rcc` | yes | `proto/qrc.cpp`: `__import("demo.qrc")` | M: a QtCore program read back a 300,000-byte random file (same SHA-256) and a text file | **Works**, small gain. No compression, ASCII names only. The kit already replaces `rcc` with a Python function |
| No separate `moc` step | yes | `proto/qtmoc.cpp`: `Q_OBJECT` carries an attribute; the hook runs Qt's `moc` and inserts its output | M: one class with a property, a signal and a slot; both connection styles compile, and the property change reached the second object | **Works on one class.** Still needs the `moc` program and a changed `Q_OBJECT`; saves a build rule, not time. Not tried on Qt's own classes |
| `moc` written as a plugin, without Qt's `moc` | partly | nothing | R: the hook lacks access levels, and signals and slots are marked by macros that vanish | **Not worth it**, now that ftlc builds `moc` |
| Prebuilt C libraries through `__import("x.s")` (seen in krampus) | unclear | nothing | E: little to gain, the back end is about 3 s of the build. N: whether calls work | **No** |
| Drop `shim.h` or the Qt patch | no | nothing | R: they define macros and change header text; no hook can do either | **No** |

Test for the `rcc` and `moc` plugins: `proto/coreplug.sh` (source `proto/plug/core.cpp`, output `raw/core-plug.txt`).

**The crash.** The compiler with plugins builds a working program when no plugin is used (`idle`, two runs). The same source file added to the program with the plain baseline also works (`control`, one run). Only the run in which the `emit` hook gets its whole-program view gives a program that crashes, in both runs. So asking for the view changes the generated program. A QtCore-only program was not affected. The cause is not known, and there is no small example. Output: `raw/chain.out`, `raw/control.out`.

## How other projects use plugins

I read the source of ten ftlc projects and searched GitHub. Only krampus and warpcc have plugins of their own.

- **krampus:** one extra file with an attribute switches on whole-program checks. I used this for the report above. It also starts other programs from a hook, which the `moc` plugin does too.
- **warpcc:** checks the call graph, and generates types from a JSON file.

Neither makes a build faster.

## Results that are not plugins

### Qt's tools built with ftlc

`proto/moc_with_ftlc.py` and `raw/moc_with_ftlc.txt`; compiler: released 0.5.0.

- `moc` and its library must be compiled in one command with one set of options. Three things differ from Qt's own build: `QT_NO_CAST_FROM_BYTEARRAY` and `QT_TYPESAFE_FLAGS` are left out, `qcborstreamwriter.cpp` is left out (its C code is already inside `moc`), and the kit's `shim.h` is included.
- `inline` is added at `qbytearrayview.h` lines 485 and 502. The functions are declared `inline` in another header, so ftlc's "multiple definition" error looks like an ftlc bug. My small example did not show it.
- `moc` gives the same output as the g++ build on all 315 files (M). For 3 of them both write nothing, which the script first counted as "different"; `proto/moc_diff.py` settles it.
- Preparing the kit took 5.5 s with these tools in place, against 13.2 s when g++ builds them (M, one run each, while another build may have been running). Building them with ftlc adds about 4.6 s.
- N: `uic`, the real `rcc`, and the tools of the full application.

### Header edits

ftlc reads a header again in every file if it has an unnamed namespace or `static` functions, or is part of an include circle. The edits remove those causes in 164 files.

| Patch (apply in order) | Files | What it does |
|---|---|---|
| `proto/qt-1-namespaces.patch` | 6 | removes unnamed namespaces |
| `proto/qt-2-circles.patch` | 16 | cuts include circles with `#ifndef` |
| `proto/qt-3-harfbuzz.patch` | 142 | `static` to `inline`, and include circles, in HarfBuzz |

Plain and edited sources in turn (`proto/combined.sh`, `raw/combined.out`); all 12 programs work:

| Compiler | Plain Qt | Edited Qt | Peak memory, plain and edited |
|---|---|---|---|
| Baseline | 54.7 / 52.8 s | 27.0 / 26.6 s | 6.5 and 5.1 GiB |
| Header memo | 20.2 / 20.5 s | 19.7 / 19.8 s | 5.0 and 5.0 GiB |
| Everything on | 11.9 / 12.1 s | 11.5 / 11.8 s | 3.8 and 3.8 GiB |

- The differences in the last two rows are under 10% and rest on two runs each.
- The include circles alone gave 43.2 s on the baseline (one run); the namespaces alone gave nothing (59.9 s, one run).
- **A seventh namespace edit, in `qplugin_p.h`, is left out.** With it the baseline still builds (32.8 / 32.4 s), but the header memo and everything-on compilers reject correct code: `operator==` is not found in `qjsoncbor.cpp` and others. The circle edits met one such error on the baseline as well, avoided by making that operator a `friend`. This points to an ftlc lookup bug that more header reuse exposes. 610 small random programs did not reproduce it.
- **Risk, not checked:** things that were separate per file are now shared. Examples are `QtPrivate::UniqueType`, used when connecting signals, and the per-file `QT_NO_DEBUG_OUTPUT` family. I ran neither Qt's tests nor the full application, and did not compile the edited headers with g++.

## What ftlc would have to add

In order of use to a Qt build:

1. **A report of why a header was read again** (a hook or a plain option): file, line, reason. This was the most useful diagnosis and needs a patched compiler today: `proto/why-headers-are-read-again.patch`, 81 lines. A plugin cannot see include circles or missing guards.
2. **A whole-program view that does not change the program** (the crash above).
3. **A hook on the tokens before analysis**, able to drop or replace them. Needed for any plugin that should save time.
4. **Access levels and member attributes in `derive`**, for a `moc` written as a plugin.
5. **Macros from `provide`**, or a stored form of analysed headers, for `__import` to act as a precompiled header.
6. **A way to name the files a plugin has read**, so that `--cache` notices changes.

## Notes on the raw data

- In the first round of `raw/compare.out`, the baseline run on edited sources failed at once because of old object files. Runs with edited sources in that file include the `qplugin_p.h` edit; use `raw/combined.out` instead.
- `raw/bisect0.out` is void for the same reason (old object files), except its first line.
- The `import_cost.py` test ran while another build used the other processors; its differences are far larger than that effect.
- In scripts and raw output `<qt>` stands for our working folder.
