# The same builds with ftlc 0.5.10

Measured on 2026-12-31, the day 0.5.10 came out (12:38 UTC), on the machine and with the commands of the [main report](../../README.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The 0.5.9 rows were run again in the same session. The page before this one is [`../0.5.9/`](../0.5.9/README.md).

**From this release on, the kit and the patches are for 0.5.10 only.** The 0.5.9 patches are in the tag
[`with-0.5.9`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.9/kit/patches) and are not maintained.

## In short

- **0.5.10 changes nothing for these builds.** Its work is in the optimizer, arm64 and the compile cache. In the C++ front end (`src/front`), where the
  faults and costs of this report are, 36 lines in three files differ, all of them for the cache's record of the files it read.
- **The Widgets program needs the same four fixes:** #1670, #1671, #1672 and #1999. The released compiler stops with the same 3 errors.
- **Times and memory are those of 0.5.9** within the variation between runs.
- **All checks pass** with the baseline and with everything on, with the same results as on 0.5.9. That includes the application's 189 test programs, built with the changed optimizer.

## Measurements

One session, rows in turn, two rounds (`first / second`). Raw outputs: [`raw/`](raw/); `raw/session.txt` has the order. A desktop session was running (load about 1.5 to 2 on 24 threads).

**Widgets program** (CPUs 0-7, 6 back-end threads, 12 GB cap):

| | Errors | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB |
|---|---|---|---|---|---|---|
| 0.5.10 released | 3 | 47.9 / 46.4 | stops at the errors |  |  | 5.63 / 5.60 |
| 0.5.10 baseline | 0 | 67.1 / 66.9 | 30.3 / 29.3 | 31.8 / 32.9 | 3.6 / 3.4 | 6.66 / 6.69 |
| **0.5.10 everything on** | 0 | **31.0 / 30.0** | 8.6 / 8.3 | 16.7 / 16.3 | 3.6 / 3.4 | **6.38 / 6.41** |
| 0.5.9 baseline | 0 | 67.9 / 66.6 | 31.0 / 29.9 | 32.3 / 31.8 | 3.6 / 3.5 | 6.70 / 6.70 |
| 0.5.9 everything on | 0 | 31.4 / 29.2 | 9.3 / 7.8 | 16.7 / 16.1 | 3.5 / 3.3 | 6.42 / 6.40 |

One run each before the session: with the four fixes only, 67.4 s and 6.95 GiB; "everything, switches off" builds a program that is byte for byte the baseline's.

**Whole application** (993 source files, 1,153 objects; 24 CPUs, 12 back-end threads, 16,000 MB cap):

| | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| 0.5.10 baseline | 129.9 / 127.0 | 50.8 / 50.4 | 63.2 / 60.8 | 11.3 / 11.7 | 14.84 / 14.82 | 975 / 975 |
| **0.5.10 everything on** | **75.0 / 74.7** | 22.9 / 21.6 | 40.9 / 40.6 | 6.4 / 6.5 | **12.94 / 12.95** | 559 / 559 |
| 0.5.9 baseline | 133.4 / 123.5 | 54.1 / 46.8 | 63.6 / 61.5 | 11.6 / 11.4 | 14.82 / 14.82 | 980 / 980 |
| 0.5.9 everything on | 67.2 / 70.1 | 17.3 / 18.5 | 38.6 / 40.5 | 6.2 / 6.2 | 12.90 / 12.91 | 559 / 559 |

**Everything on is probably not slower than on 0.5.9, although this table looks like it.** In the session it always ran right after the 0.5.9 row. Two more runs of each in the
other order gave 70.1 / 73.0 s for 0.5.10 and 71.9 / 69.1 s for 0.5.9 (`raw/app/*.x*.txt`). The number of instructions is the same. Four runs each cannot rule out a difference of a few percent.

## The port

- `widgets-fixes` and the four one-part patches in [`patches/`](patches/) are the 0.5.9 ones, unchanged.
- The baseline had one conflict: a line of our memory log beside new cache code in `driver/main.cpp`. Both were kept. The added and removed lines of all three kit patches are the same as for 0.5.9.
- Each of the four fixes is still needed: leaving one out gives the errors [listed for 0.5.9](../0.5.9/README.md#what-the-widgets-program-needs) ([`raw/checks/two-out.txt`](raw/checks/two-out.txt)).

## Checks

| Check | Baseline | Everything on |
|---|---|---|
| Widgets program | 0 errors, prints the two lines | the same |
| 19 QtCore tests against GCC | 19 of 19 the same | 19 of 19 the same |
| The application's 189 test programs | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| Application start without network | still running after 10 s; the picture of the first window is the same file as on 0.5.9 | the same |
| Issue texts, reproducers of what Qt needs, small examples, file-order variations, generated programs | as on 0.5.9 | as on 0.5.9 |

- Every issue text's example gives the same result with released 0.5.9 and 0.5.10 ([`older-issue-texts-0.5.9-0.5.10.txt`](older-issue-texts-0.5.9-0.5.10.txt)); so #1670 to #1673 and #1999 are still there.
- `kit/build_compilers.sh` with the 0.5.10 source and the patches published here builds `sixfix`, `baseline` and `everything` compilers that are byte for byte the measured ones.

[Known limits](../0.5.9/README.md#known-limits) are those of 0.5.9.

## Not done

- Released 0.5.10 and the four-fix compiler on the application.
- The one-word change in Qt ([0.5.9 page](../0.5.9/README.md#one-word-in-qt)) by itself.
- The commands of #493 and #675 (part 4 of the re-check script).
- arm64, and 0.5.10's changes to the compile cache: all builds here run with the cache off.
- ftlc's own tests. The patches are evidence and a starting point, not merge-ready code.

## Files

| Path | What |
|---|---|
| `RECHECK-0.5.9-to-0.5.10.md` | output of [`../recheck.py`](../recheck.py), parts 1 to 3 |
| `older-issue-texts-0.5.9-0.5.10.txt` | every issue text's example on both releases |
| `patches/` | the four fixes that the Widgets program needs, one file each |
| `scripts/` | the merges, builds and checks as run (paths are ours: `<qt>` is our project folder) |
| `raw/` | outputs of the measuring session and of the checks |
| [`../../kit/patches/`](../../kit/patches/) | `widgets-fixes-0.5.10.patch`, `baseline-0.5.10.patch`, `everything-on-baseline-0.5.10.patch` |
