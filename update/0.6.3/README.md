# The same builds with ftlc 0.6.3

Measured on 2027-01-02, the day 0.6.3 came out (12:36 UTC), on the machine and with the commands of the [original report](../../history/0.4.28.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The 0.6.1 rows were run in the same session. The page before this one is [`../0.6.1/`](../0.6.1/README.md); 0.6.2, which came out between the two, has no page of its own.

**From this release on, the kit and the patches are for 0.6.3 only.** The 0.6.1 patches are in the tag
[`with-0.6.1`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.6.1/kit/patches) and are not maintained.

## In short

- **0.6.3 changes nothing for these builds.** The released compiler stops on the Widgets program with the same 3 errors, it needs the same four fixes
  (#1670, #1671, #1672 and #1999), and times, memory and instruction counts are those of 0.6.1.
- **The patches carry over without a conflict.** The three kit patches change the same lines as for 0.6.1; only their line numbers moved.
- **The times are higher than on the 0.6.1 page, and that is the machine again.** 0.6.1 is slower by as much in this session. [Why](#why-the-times-are-higher).
- **All checks pass** with the baseline and with everything on, with the same results as on 0.6.1.

## Measurements

One session, one build at a time, two rounds (`first / second`), the second round in the opposite order. Raw outputs: [`raw/`](raw/); `raw/session.txt` has the order.
"Fewer re-reads" is the kit's [optional patch for six Qt headers](../0.5.10/README.md#fewer-re-reads-six-qt-headers).

**Widgets program** (CPUs 0-7, 6 back-end threads, 12 GB cap):

| | errors | wall, s | CPU user+system, s | read, s | analyse, s | lower, s | back end, s | peak, GiB |
|---|---|---|---|---|---|---|---|---|
| 0.6.3 released | 3 / 3 | 38.0 / 35.0 | 39 / 35 | - / - | - / - | - / - | - / - | 5.77 / 5.82 |
| 0.6.3 baseline | 0 / 0 | 52.5 / 51.0 | 68 / 66 | 21.1 / 20.1 | 27.7 / 27.2 | 0.4 / 0.4 | 3.0 / 3.0 | 6.74 / 6.71 |
| 0.6.3 everything on | 0 / 0 | 19.3 / 19.0 | 32 / 31 | 2.6 / 2.6 | 13.5 / 13.2 | 0.4 / 0.4 | 2.6 / 2.6 | 6.43 / 6.44 |
| 0.6.3 baseline, fewer re-reads | 0 / 0 | 44.4 / 44.3 | 59 / 59 | 16.2 / 16.3 | 24.6 / 24.4 | 0.3 / 0.3 | 3.0 / 3.0 | 6.16 / 6.17 |
| 0.6.3 everything on, fewer re-reads | 0 / 0 | 12.8 / 12.9 | 24 / 25 | 1.4 / 1.4 | 8.2 / 8.4 | 0.4 / 0.4 | 2.6 / 2.6 | 4.84 / 4.81 |
| 0.6.1 baseline | 0 / 0 | 53.1 / 51.2 | 68 / 66 | 21.5 / 20.5 | 27.8 / 27.0 | 0.4 / 0.4 | 3.0 / 2.9 | 6.69 / 6.71 |
| 0.6.1 everything on | 0 / 0 | 19.3 / 18.9 | 32 / 31 | 2.6 / 2.6 | 13.5 / 13.2 | 0.4 / 0.4 | 2.6 / 2.6 | 6.43 / 6.41 |

**Whole application** (993 source files, 1,153 objects; 24 CPUs, 12 back-end threads, 16,000 MB cap):

| | wall, s | read, s | analyse, s | lower, s | back end, s | peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|---|
| 0.6.3 baseline | 111.5 / 106.3 | 42.7 / 39.7 | 56.6 / 54.6 | 1.0 / 0.9 | 9.1 / 8.9 | 14.83 / 14.85 | 975 / 975 |
| 0.6.3 everything on | 50.1 / 44.4 | 11.2 / 7.1 | 31.2 / 29.8 | 0.9 / 0.9 | 5.4 / 5.0 | 12.94 / 12.97 | 559 / 559 |
| 0.6.3 baseline, fewer re-reads | 93.2 / 93.1 | 32.3 / 32.2 | 48.6 / 48.7 | 0.9 / 1.0 | 9.1 / 9.1 | 14.25 / 14.25 | 875 / 875 |
| 0.6.3 everything on, fewer re-reads | 32.2 / 31.7 | 4.8 / 4.9 | 19.7 / 18.9 | 0.9 / 0.8 | 5.3 / 5.2 | 10.38 / 10.40 | 450 / 450 |
| 0.6.1 baseline | 107.4 / 105.0 | 39.8 / 39.2 | 55.2 / 53.6 | 1.1 / 0.9 | 9.0 / 9.0 | 14.82 / 14.83 | 976 / 976 |
| 0.6.1 everything on | 51.0 / 45.3 | 10.7 / 8.0 | 31.8 / 29.7 | 0.9 / 0.9 | 5.6 / 5.0 | 12.98 / 12.98 | 559 / 560 |

One run each after the session: with the four fixes only, 47.2 s and 7.04 GiB; "everything, switches off" builds a program that is byte for byte the baseline's.

### Why the times are higher

The [0.6.1 page](../0.6.1/README.md#why-the-times-are-lower) was measured hours after a restart of the machine; this one a day and a half after it. ftlc asks Linux for huge pages, and a machine that has run longer has fewer to give. The Widgets program, 0.6.1 both times:

| 0.6.1 | 2027-01-01, hours after a restart | 2027-01-02, 35 hours after it |
|---|---|---|
| Baseline | 49.0 / 47.5 s, 0.5 to 0.6 million page faults, 2 s system time | 53.1 / 51.2 s, 1.7 to 2.1 million, 8 to 9 s |
| Everything on | 18.2 / 18.5 s, 0.1 million page faults, 1 s system time | 19.3 / 18.9 s, 0.4 to 0.5 million, 2 to 3 s |

The application's baseline went from 89 s to 105 to 107 s with the same compiler. As before, the cause is inferred from the page faults and the system time, not tested separately.
User CPU time, peak memory and instruction counts did not move, so those can be compared across pages. Times cannot.

## What is in the release, seen from here

- **0.6.2** (2027-01-01) changed 53 source files against 0.6.1, 42 of them in the runtime and the standard library. In the C++ front end it changed 70 lines in five files (`sema_consteval.cpp`, `sema_classes.cpp`, `sema_library.cpp`, `sema_coroutines.cpp`, `parser_impl.h`), and 83 lines in three files of the optimizer.
- **0.6.3** changed 13 files against 0.6.2, all in the runtime: new maths functions, name lookup through DNS, and the web server. The compiler's own code is that of 0.6.2.
- Upstream's notes for both releases are in the source archive (`docs/changes/v0.6.2.md`, `v0.6.3.md`). They do not name any of the issues this report depends on, and all four were still open on 2027-01-02.

### `ftlc-cuda`

As on 0.6.1: the released `ftlc-cuda` 0.6.3 accepts the examples of #1670, #1671, #1672 and #1673 and rejects the one of #1999 ([`raw/checks/cuda-examples.txt`](raw/checks/cuda-examples.txt)).
On the Widgets program it stops with the same 7 errors (#1999, and six times `invalid operands ... to binary 'operator%'`), after 123 s and 11.7 GiB ([`raw/widgets/ftlc-cuda.txt`](raw/widgets/ftlc-cuda.txt)). One run.

## The port

- **A three-way merge per file, with no conflict** ([`scripts/merge3.sh`](scripts/merge3.sh), [`scripts/merge_speed.sh`](scripts/merge_speed.sh)). The 0.6.1 patches for the four fixes and for the baseline also apply to the clean 0.6.3 source as they are, and the speed patch applies on top of the baseline ([`RECHECK-0.6.1-to-0.6.3.md`](RECHECK-0.6.1-to-0.6.3.md), part 3).
- **The patches are for the normal compiler.** We have not built `ftlc-cuda` with them.
- Each of the four fixes is still needed: leaving one out gives the errors [listed for 0.5.9](../0.5.9/README.md#what-the-widgets-program-needs) ([`raw/checks/two-out.txt`](raw/checks/two-out.txt)).

## Checks

| Check | Baseline | Everything on |
|---|---|---|
| Widgets program, with and without the six-header patch | 0 errors, prints the two lines | the same |
| 19 QtCore tests against GCC | 19 of 19 the same | 19 of 19 the same |
| The application's 189 test programs | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| The same with the six-header patch | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| Application start without network, with and without the six-header patch | still running after 10 s; the picture of the first window is the same file as from the 0.6.1 program | the same |
| Reproducers of what Qt needs, small examples, file-order variations, generated programs | as on 0.6.1 | as on 0.6.1 |

- All 151 examples of our issue texts give the same result with released 0.6.1 and 0.6.3 ([`older-issue-texts-0.6.1-0.6.3.txt`](older-issue-texts-0.6.1-0.6.3.txt)). None of the rows of `recheck.py` is marked as changed.
- One of the 10,000 generated programs behaves differently with the released compilers, wrongly on both: under the check's 6 GB limit, 0.6.1 and 0.6.2 end with `std::bad_alloc`, and 0.6.3 gives a false `call to 'operator==' is ambiguous`. The baseline and everything on give the same results as on 0.6.1.
- `kit/build_compilers.sh` with the 0.6.3 source and the patches published here builds `sixfix`, `baseline` and `everything` compilers that are byte for byte the measured ones.

[Known limits](../0.5.9/README.md#known-limits) are those of 0.5.9.

## Not done

- Released 0.6.3 and the four-fix compiler on the application.
- 0.6.2 on these builds: it was used for [`../../follow-ups/five-seconds/`](../../follow-ups/five-seconds/README.md) only.
- QtCore's 19 tests with the six changed headers.
- The new maths functions, the FTL libraries, FTL TS, CUDA, OpenMP, and arm64.
- ftlc's own tests. The patches are evidence and a starting point, not merge-ready code.

## Files

| Path | What |
|---|---|
| `RECHECK-0.6.1-to-0.6.3.md` | output of [`../recheck.py`](../recheck.py), all five parts |
| `older-issue-texts-0.6.1-0.6.3.txt` | every issue text's example on both releases |
| `patches/` | the four fixes that the Widgets program needs, one file each (the same files as for 0.6.1) |
| `scripts/` | the merges, builds and checks as run (paths are ours: `<qt>` is our project folder) |
| `raw/` | outputs of the measuring session and of the checks |
| [`../../kit/patches/`](../../kit/patches/) | `widgets-fixes-0.6.3.patch`, `baseline-0.6.3.patch`, `everything-on-baseline-0.6.3.patch` |
