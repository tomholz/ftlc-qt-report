# The same builds with ftlc 0.6.1

Measured on 2027-01-01, the day 0.6.1 came out (07:15 UTC), on the machine and with the commands of the [original report](../../history/0.4.28.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The 0.5.11 rows were run in the same session. The page before this one is [`../0.5.10/`](../0.5.10/README.md); 0.5.11 and 0.6.0 have no page of their own.

**From this release on, the kit and the patches are for 0.6.1 only.** The 0.5.10 patches are in the tag
[`with-0.5.10`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.10/kit/patches) and are not maintained.

## In short

- **0.6.1 changes nothing for these builds.** The released compiler stops on the Widgets program with the same 3 errors, it needs the same four fixes
  (#1670, #1671, #1672 and #1999), and times and memory are those of 0.5.11.
- **The times are much lower than on our earlier pages, and that is the machine, not ftlc.** 0.5.11 got faster by as much, on the same day. [Why](#why-the-times-are-lower).
- **`ftlc-cuda`, the second compiler that 0.6.0 introduced, accepts the examples of #1670, #1671, #1672 and #1673.** The normal compiler still rejects them. [More](#ftlc-cuda).
- **All checks pass** with the baseline and with everything on, with the same results as on 0.5.11.

## Measurements

One session, one build at a time, two rounds (`first / second`), the second round in the opposite order. Raw outputs: [`raw/`](raw/); `raw/session.txt` has the order.
"Fewer re-reads" is the kit's [optional patch for six Qt headers](../0.5.10/README.md#fewer-re-reads-six-qt-headers).

**Widgets program** (CPUs 0-7, 6 back-end threads, 12 GB cap):

| | errors | wall, s | CPU user+system, s | read, s | analyse, s | lower, s | back end, s | peak, GiB |
|---|---|---|---|---|---|---|---|---|
| 0.6.1 released | 3 / 3 | 33.9 / 31.6 | 34 / 32 | - / - | - / - | - / - | - / - | 5.83 / 5.85 |
| 0.6.1 baseline | 0 / 0 | 49.0 / 47.5 | 61 / 60 | 18.6 / 18.4 | 27.3 / 26.0 | 0.2 / 0.2 | 2.7 / 2.8 | 6.73 / 6.74 |
| 0.6.1 everything on | 0 / 0 | 18.2 / 18.5 | 30 / 30 | 2.6 / 2.6 | 12.5 / 12.7 | 0.4 / 0.4 | 2.6 / 2.6 | 6.48 / 6.48 |
| 0.6.1 baseline, fewer re-reads | 0 / 0 | 42.0 / 42.8 | 54 / 54 | 15.5 / 15.5 | 23.4 / 24.2 | 0.2 / 0.2 | 2.7 / 2.8 | 6.18 / 6.19 |
| 0.6.1 everything on, fewer re-reads | 0 / 0 | 12.8 / 12.7 | 24 / 24 | 1.4 / 1.4 | 8.3 / 8.2 | 0.4 / 0.4 | 2.6 / 2.6 | 4.83 / 4.83 |
| 0.5.11 baseline | 0 / 0 | 48.9 / 47.3 | 61 / 60 | 18.4 / 17.9 | 27.4 / 26.2 | 0.2 / 0.2 | 2.8 / 2.8 | 6.73 / 6.75 |
| 0.5.11 everything on | 0 / 0 | 18.3 / 18.7 | 30 / 30 | 2.6 / 2.7 | 12.6 / 12.9 | 0.4 / 0.4 | 2.6 / 2.6 | 6.46 / 6.47 |

**Whole application** (993 source files, 1,153 objects; 24 CPUs, 12 back-end threads, 16,000 MB cap):

| | wall, s | read, s | analyse, s | lower, s | back end, s | peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|---|
| 0.6.1 baseline | 88.8 / 89.2 | 31.6 / 32.2 | 47.9 / 47.6 | 0.6 / 0.7 | 7.7 / 7.7 | 14.91 / 14.89 | 976 / 976 |
| 0.6.1 everything on | 40.5 / 38.4 | 6.6 / 6.4 | 27.8 / 26.1 | 0.8 / 0.8 | 4.6 / 4.5 | 13.01 / 13.04 | 559 / 559 |
| 0.6.1 baseline, fewer re-reads | 76.4 / 77.6 | 25.6 / 26.4 | 41.7 / 41.6 | 0.6 / 0.7 | 7.7 / 8.0 | 14.32 / 14.27 | 876 / 876 |
| 0.6.1 everything on, fewer re-reads | 28.9 / 29.4 | 4.9 / 5.0 | 18.2 / 18.5 | 0.8 / 0.8 | 4.6 / 4.5 | 10.48 / 10.45 | 451 / 451 |
| 0.5.11 baseline | 90.3 / 89.0 | 32.4 / 32.0 | 48.5 / 47.5 | 0.6 / 0.6 | 7.8 / 7.7 | 14.93 / 14.91 | 976 / 976 |
| 0.5.11 everything on | 41.9 / 38.3 | 6.8 / 6.4 | 28.7 / 26.1 | 0.9 / 0.8 | 4.6 / 4.5 | 12.97 / 13.04 | 559 / 559 |

One run each before the session: with the four fixes only, 46.5 s and 7.03 GiB; "everything, switches off" builds a program that is byte for byte the baseline's.

### Why the times are lower

ftlc asks Linux for huge pages. The machine was restarted between yesterday's measurements and these, and since then it has had enough of them to give. The Widgets program, 0.5.11 both times:

| 0.5.11 | 2026-12-31, after 11 days without a restart | 2027-01-01, after a restart |
|---|---|---|
| Baseline | 62.2 / 65.2 s, 4.3 million page faults, 16 to 22 s system time | 48.9 / 47.3 s, 0.5 to 0.8 million, 2 s |
| Everything on | 30.1 / 30.7 s, 3.3 million page faults, 16 to 17 s system time | 18.3 / 18.7 s, 0.1 million, 1 s |

Compiler, sources, kernel version and commands are the same; the cause is inferred from the page faults and the system time, not tested separately.
Peak memory and instruction counts barely move, so those can be compared across pages. Times cannot. Anyone who measures ftlc should print the page faults beside the time.

## What is in the release, seen from here

0.6.0 adds 131,000 lines: the FTL libraries, and a second build of the compiler with CUDA and OpenMP. Nearly all of the new front-end code stands between `#if FTLC_CUDA` and `#endif` and
is not in the normal compiler. With those parts taken out ([`scripts/strip_cuda.py`](scripts/strip_cuda.py)), the C++ front end differs from 0.5.11's in about 250 lines in 12 files, most of them for loading the library.

### `ftlc-cuda`

The CUDA build has its own version of the code that keeps the files of one command apart. We ran the released `ftlc-cuda` 0.6.1 on ordinary C++, without any CUDA ([`scripts/cuda-examples.sh`](scripts/cuda-examples.sh)):

| Issue | g++ | ftlc 0.6.1 | ftlc-cuda 0.6.1 |
|---|---|---|---|
| [#1670](https://github.com/rysana-os/ftlc/issues/1670) | exit 4 | `use of undeclared identifier` | exit 4 |
| [#1671](https://github.com/rysana-os/ftlc/issues/1671) | exit 1 | `no matching function` | exit 1 |
| [#1672](https://github.com/rysana-os/ftlc/issues/1672) | exit 1 | `redefinition of 'erase'` | exit 1 |
| [#1673](https://github.com/rysana-os/ftlc/issues/1673) | exit 6 | `call ... is ambiguous` | exit 6 |
| [#1999](https://github.com/rysana-os/ftlc/issues/1999) | exit 5 | `multiple definition` | `multiple definition` |

It is not a way to build Qt yet. On the Widgets program it stops with 7 errors: #1999, and six times `invalid operands ... to binary 'operator%'` where Qt's string builder meets `HexString`, which neither
our patched compilers nor g++ reject. It took 117 s and 11.9 GiB to get there, against 32 to 34 s and 5.8 GiB for the normal compiler, which stops earlier. One run. We have no small example of the `operator%` error.

## The port

- **The four fixes and both large patches carry over without a change of meaning.** All conflicts came from new CUDA code standing next to our lines.
  A merge of the two sources with the CUDA parts taken out has no conflict at all, and the published patches give exactly that merge when the CUDA parts are taken out of the patched source
  ([`scripts/check_plain.sh`](scripts/check_plain.sh)).
- **The patches are for the normal compiler.** We have not built `ftlc-cuda` with them.
- Each of the four fixes is still needed: leaving one out gives the errors [listed for 0.5.9](../0.5.9/README.md#what-the-widgets-program-needs) ([`raw/checks/two-out.txt`](raw/checks/two-out.txt)).

## Checks

| Check | Baseline | Everything on |
|---|---|---|
| Widgets program, with and without the six-header patch | 0 errors, prints the two lines | the same |
| 19 QtCore tests against GCC | 19 of 19 the same | 19 of 19 the same |
| The application's 189 test programs | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| The same with the six-header patch | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| Application start without network, with and without the six-header patch | still running after 10 s; the picture of the first window is the same file as from the 0.5.11 program started the same day | the same |
| Reproducers of what Qt needs, small examples, file-order variations, generated programs | as on 0.5.11 | as on 0.5.11 |

- All 145 examples of our issue texts give the same result with released 0.5.11 and 0.6.1 ([`older-issue-texts-0.5.11-0.6.1.txt`](older-issue-texts-0.5.11-0.6.1.txt)).
- Two of the 10,000 generated programs behave differently, both wrongly on both releases: on one, 0.5.11 gives a false error and 0.6.1 crashes; on the other it is the reverse. Both releases crash on about 70 programs of this kind.
- `kit/build_compilers.sh` with the 0.6.1 source and the patches published here builds `sixfix`, `baseline` and `everything` compilers that are byte for byte the measured ones.

[Known limits](../0.5.9/README.md#known-limits) are those of 0.5.9.

## Not done

- Released 0.6.1 and the four-fix compiler on the application.
- 0.6.0 itself: only 0.6.1, which came out two hours later, was downloaded and run.
- QtCore's 19 tests with the six changed headers.
- The FTL libraries, CUDA, OpenMP, and arm64.
- ftlc's own tests. The patches are evidence and a starting point, not merge-ready code.

## Files

| Path | What |
|---|---|
| `RECHECK-0.5.11-to-0.6.1.md` | output of [`../recheck.py`](../recheck.py), all five parts |
| `older-issue-texts-0.5.11-0.6.1.txt` | every issue text's example on both releases |
| `patches/` | the four fixes that the Widgets program needs, one file each |
| `scripts/` | the merges, builds and checks as run (paths are ours: `<qt>` is our project folder) |
| `raw/` | outputs of the measuring session and of the checks |
| [`../../kit/patches/`](../../kit/patches/) | `widgets-fixes-0.6.1.patch`, `baseline-0.6.1.patch`, `everything-on-baseline-0.6.1.patch` |
