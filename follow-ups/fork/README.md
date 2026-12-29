# The fork `pakompom/ftlc --separate` and our Qt build

Labels: **[M]** measured here, **[R]** read in the source, not run, **[E]** estimated, **[A]** the fork author's figure, **[N]** not checked.
Machine: 24 threads, 30 GB, x64 Linux. Every run of the fork, and of programs it built, was in `scripts/box.sh` (a sandbox without network). Measured on 2026-12-28. Part of the [follow-ups](../README.md) to the main report.

## Recommendation

**Use it for the development build, not yet for releases.** No port is needed: it runs on x64 Linux today. With nine small patches it builds the whole application, passes all 189 test commands at `-O3`, and turns a 36 s build into about 23.5 s clean and 0.4-3.6 s after an edit [M].

**Do not use it unpatched.** The unmodified fork silently generates wrong code at `-O1` and above for a pattern Qt uses: `QDateTime` `<` and `>` gave wrong answers in our rate limiter. We found the cause and a one-line fix (below). The Linux code is hours old, and our tests found two wrong-code bugs in one day, so expect more.

Told to the fork's author on #870 the same day:
1. The two bugs (`repro/`, `small-struct-return.patch`; the weak-symbol case).
2. That their two newest commits, which showed "essentially unchanged" on the Widgets example, save about 18% time and half the memory on a JSON-heavy application.

## Whole application (993 sources + 1,153 objects, `-O3`) [M]

| Compiler | Objects | Main command | Total | CPU (main) | Peak memory |
|---|---:|---:|---:|---:|---:|
| Fork, tested version (`fk4`), 24 jobs | 4.0 / 4.4 s | 19.3 / 19.4 s | **23.3 / 23.8 s** | 395 / 398 s | **3.9 / 3.75 GiB** |
| Fork `fe1f8bc` + fixes (`fk1b`), 24 jobs | 4.3 / 4.4 s | 24.2 / 24.4 s | 28.5 / 28.8 s | 491 / 495 s | 8.2 / 8.3 GiB |
| Ours, everything on (`l4`), one command | see note | 35.8 / 35.6 s | - | 87 / 87 s | 9.7 GiB |
| Ours, everything on, unused bodies checked (`l4s`) | see note | 41.4 / 40.7 s | - | 95 / 95 s | 10.1 GiB |
| Ours, 0.5.0 + correctness fixes only | see note | 143.5 / 142.8 s | - | 215 / 216 s | 15.5 GiB |

- Note: our one-command rows reuse existing source-carrying objects; making those is not in the time.
- Memory: fork = summed anonymous memory of all processes; ours = peak resident memory of the one process. Not quite the same quantity.
- CPU is user+system. The fork spends about 4.5 times our CPU; on a machine with few cores it would lose the clean build [E].
- With 12 jobs, `fk1` (without the #169 fix) took 25.8 / 25.7 s, 276 s CPU, 6.2 / 6.3 GiB for the main command. `fk4` was not run with 12 jobs [N].
- Commands: `scripts/app_objects.py`, `scripts/app_link.py` through `scripts/fk.py`; ours `scripts/one-command.sh`. Raw: `raw/fk-final{1,4}-*`, `raw/session-fork-app.log`.

### After an edit (`fk4`, linked program, two runs) [M]

| Edit | Rebuilt | Time |
|---|---:|---:|
| nothing | 1 | 0.37 / 0.39 s (`main.cpp` uses `__TIME__`, so it is always rebuilt) |
| `fieldvalidity.cpp` | 2 | 0.47 / 0.45 s |
| `mainwindow.cpp` | 3 / 2 | 0.66 / 0.65 s |
| `json_readers.cpp` (heaviest JSON file) | 3 / 2 | 1.15 / 1.06 s |
| `poe/types/item.h` | 66 | 3.6 / 3.6 s |

Our compiler does a full build (about 36 s) for each. Raw: `raw/fk-wg-*`. An edit to a central Qt header was not run; about 1,000 files would rebuild, so close to a clean build [E].

### Is the program right? [M]

| Test runner build | Test commands passing (of 189) |
|---|---:|
| Ours, `-O0` and `-O3` | 189, 189 |
| Fork + five patches, `-O0` | 141: our patch #169 was missing; upstream bug, not the fork's |
| Fork + #169, `-O0` | 189 |
| Fork + #169, **`-O3`** | **183**: wrong code, fork bug 1 below |
| Fork + #169 + our fix (`fk4`), `-O3` | **189** (3,424 checks, twice) |

- Speed of the `-O3` program: the test suite uses 10.2 s CPU, ours 10.1 s. No visible loss from missing cross-file inlining here. At `-O0` the fork's program uses 4 times more CPU than ours (41.7 against 10.3 s).
- Application start: first window identical, byte for byte, to our baseline's screenshot. Size 48.0 MB.
- [N]: the 19 QtCore tests, HTTPS, real use beyond the login window, the fork's own test suite.

## The two fork bugs

**1. Small struct returned from another file loses its sign (wrong code, `--separate`, `-O1` up)** [M]
A function in another file returns a one-byte struct holding -1; the caller tests the whole 32-bit register instead of the byte. `Qt::weak_ordering` is such a struct, so `QDateTime` comparisons break. In `src/ir/mem2reg.cpp` the check for "upper bits may be junk" knows `Call` but not `Trunc(Call)`, the form a struct return takes. Reproducer `repro/struct-return/`: expected `1 0`, fork prints `0 1`; also at the pristine tip `13009c1`. Whole-program mode is right. Fix: `small-struct-return.patch`.

**2. Weak functions** [M, on `fe1f8bc`; the tip still needs the link fix]
An undefined weak function stops the link (`__interceptor_vfork` in Qt's `qprocess_unix.cpp`). Worse, calling a function that is *declared* weak and defined in another file silently returns 0 (`src/ir/lower.cpp`, weak call without a body). Our `weak-undefined.patch` only fixes the link. **The wrong-code part is not fixed**: with the fork, `QProcess` uses `fork` instead of `vfork`.

**Checked later the same day at the fork's newer revision `e629f44`** (which merges upstream 0.5.2) [M]: bug 1 is gone, because the merge replaced that code in `mem2reg.cpp`, and our patch for it no longer applies. Bug 2 is still there: `repro/weak/` (two files) prints `0` instead of `42` with `--separate` at `-O0` and `-O3`, and `42` in whole-program mode. The application was not built at that revision. Both were reported to the fork's author in a [comment on #870](https://github.com/rysana-os/ftlc/issues/870#issuecomment-8165255366).

## Which patches are needed (tip `13009c1`) [M]

Unpatched, 17 of 993 sources fail, the same 17 as released 0.5.0 one file at a time. Leaving one patch out at a time:

| Patch | Without it |
|---|---|
| #121 | 12 files fail (glaze static assertion) |
| #122 | 12 files fail (glaze constant expressions) |
| #184 | 5 QtNetworkAuth files fail |
| #169 | compiles, but reading characters from JSON crashes |
| weak-undefined | link fails |
| small-struct-return | wrong code at `-O1` and above |
| #202, #203 | compiles; effect at run time not checked |
| 14-pack-element (ours, speed) | 19.8-20.3 s instead of 19.3-19.6 s: small |

All nine together: `fork-13009c1-to-tested.patch`.

## Do our front-end changes help inside separate mode? Yes [M]

The fork's two newest commits adapt our friend filtering (05, 08) and the #863 memo. The author saw no change on Widgets (26.31 against 26.62 s) [A]. On the application they are what separates `fk1b` from `fk4`:

| | before (`fk1`, `fk1b`) | with them |
|---|---:|---:|
| Clean, main command | 24.3 s | 19.8-20.3 s, then 19.3-19.6 s with 14 |
| Peak memory | 8.2 GiB | 3.9-4.05 GiB |
| `json_readers.cpp` edit | 4.2 s | 1.1 s |
| `item.h` edit | 8.1 s | 3.6 s |

Patches 05, 08, 12 and 13 already have equivalents in the tip; 01, 07 and 14 apply cleanly; 02, 03, 04, 06, 09, 10 and 11 conflict and were not ported. The header memo cannot help across processes [R]. (Inside a group of files in one process it does: see [`../batching/`](../batching/README.md).)

## Widgets kit, `fe1f8bc`, two runs [M]

| | Main command | CPU user+sys | Peak memory |
|---|---:|---:|---:|
| Fork `--separate`, 24 jobs | 10.9 / 10.8 s | 195+43 s | 3.70 / 3.62 GiB |
| Fork `--separate`, 12 jobs | 12.4 / 12.5 s | 130+11 s | 2.29 / 2.35 GiB |
| Ours, everything on (`l4`) | 11.3 / 11.2 s | 24+6 s | 4.04 GiB |
| Ours, unused bodies checked (`l4s`) | 13.4 / 13.5 s | 27+7 s | 4.29 GiB |
| Ours, correctness fixes only | 55.1 / 55.0 s | 58+20 s | 6.5 GiB |
| Fork, whole program | 92.2 / 91.1 s | 91+31 s | 11.1 GiB |

Edits, ours / author's [A]: nothing 0.02 / 0.014 s; `hello.cpp` 0.43 and 0.36 / 0.533 s; `qcolor.cpp` 0.17 / 0.214 s; `qwidget_p.h` 4.6 and 4.5 / 8.69 s (119-120 of 808 rebuilt). Output `label 1`, `color #223344`, and the edited colour appeared. The author's claims hold in kind; this machine is faster. At 24 jobs the clean build ties with our `l4`, at 12 it is slightly behind, as they said.

## What the fork does [R]

- `src/driver/separate.cpp`: one process per changed source; machine-code objects and a dependency file in `<output>.ftlc/`. A header change rebuilds exactly its users. Changing options or the compiler rebuilds all.
- `src/backend/native.cpp`: private object format (`FTLC-X02`), not ELF, and its own linker. GCC cannot link these objects and the fork cannot link GCC's. Shared libraries can be linked, not produced.
- Given up: cross-file inlining and one-definition checks (duplicate inline functions are merged silently). Gained: per-file state as in GCC, so the #90 kind of problem goes away.
- Size against 0.5.1 (tip): 379 files, +14,247/-2,376. Tests 256 files; front end 30 files +2,835; driver 8 files +1,289; backend 5 files +1,208; code generators 7 files +1,095; IR 18 files +1,051.
- Apple only: `os/macos/*`, `arch/a64/*`, `--live`, `arm_neon.hpp`. The Linux port (`0ccb58f`..`414dd25`) covers calling convention, glibc threads, dynamic ELF linking and native objects.
- Upstream 0.5.0 writes ELF executables only. Its `-c` objects hold source text, so **a split driver on top of upstream gains nothing**. #384 is a C-only ELF object proposal, #541 a macOS report, #675 the "edit = full build" issue.

## Risks

- Wrong code: two bugs found, one only partly fixed. Keep our whole-program build for releases and compare tests at `-O3`, not `-O0`: bug 1 is invisible at `-O0`.
- Linux code written the same day, one author, AI-assisted; no CI runs seen.
- Private format and a separate branch: we depend on the author following upstream. Upstream 0.5.2 repairs #169 and #211 itself ([`../../update/0.5.0/`](../../update/0.5.0/README.md)); the fork tested here is based on 0.5.1.
- Not supported: variadic callbacks from native code, thread-local imports, GNU linker scripts [R].

## What it contradicts in our reports

- "Every build is a full build" and "separately compiled libraries are the main obstacle": true for upstream, not for this fork.
- The released compiler's errors on Qt come mostly from compiling everything in one program: released 0.5.0, one process per file, gets through all Widgets files without the 403 errors it gives in one command (front end and code generation, no link) [M]. Of the application's 993 files, 17 fail that way.
- Still true: upstream `-c` and `--cache` do not save work on an edit ([R]; `--cache` not re-run).

## Repeating it

1. Compiler: `src/` of fork commit `13009c1`, then from its parent folder `patch -p1 < fork-13009c1-to-tested.patch`, then `scripts/build.sh` (the commands of the fork's `docs/build.md`; about 3 s with released 0.5.1).
2. Objects: add `--separate -c`. Final command: add `--separate`, leave `FTLC_NOCACHE` unset, keep the same output path. `FTLC_JOBS` sets the number of processes.
3. Old source-carrying objects must be rebuilt; `scripts/objects.py` recovers their options.

Built compilers and programs are local and not published (`fk4` in the tables is the tested compiler). `scripts/warm_app.py` edits a copy of the application's sources, never the originals.
Timings labelled `fk1` and `fk2` in `raw/` used compilers without #169: fine for time, not for correctness.

Not published: the built compilers and programs, and the raw files over 0.4 MB (the dependency list of the application and the output of the split-front-end estimates).
