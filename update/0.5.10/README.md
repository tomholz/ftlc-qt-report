# The same builds with ftlc 0.5.10

Measured on 2026-12-31, the day 0.5.10 came out (12:38 UTC), on the machine and with the commands of the [original report](../../history/0.4.28.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The 0.5.9 rows were run again in the same session. The page before this one is [`../0.5.9/`](../0.5.9/README.md).

**From this release on, the kit and the patches are for 0.5.10 only.** The 0.5.9 patches are in the tag
[`with-0.5.9`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.9/kit/patches) and are not maintained.

## In short

- **0.5.10 changes nothing for these builds.** Its work is in the optimizer, arm64 and the compile cache. In the C++ front end (`src/front`), where the
  faults and costs of this report are, 36 lines in three files differ, all of them for the cache's record of the files it read.
- **The Widgets program needs the same four fixes:** #1670, #1671, #1672 and #1999. The released compiler stops with the same 3 errors.
- **Times and memory are those of 0.5.9** within the variation between runs.
- **Six changed Qt headers** take everything on to 51.2 / 52.1 / 52.9 s and 10.3 GiB on the application. New here, and optional: [below](#fewer-re-reads-six-qt-headers).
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

## Fewer re-reads: six Qt headers

ftlc shares one read of a header between files unless the header holds something that each file must have for itself. The [one word in Qt](../0.5.9/README.md#one-word-in-qt) of the 0.5.9 page
was one such case; a trace of what is still read again led to five more headers.
[`kit/patches/qtbase-6.12.1-fewer-rereads.patch`](../../kit/patches/qtbase-6.12.1-fewer-rereads.patch) changes 20 lines, on top of the kit's Qt patch; `build_widgets.py --qt-fewer-rereads` applies it.

| Header | Change |
|---|---|
| `qbytearrayalgorithms.h` | `toIntegral` is no longer `static` (the one word) |
| `qnumeric_p.h` | `convertDoubleTo` and its neighbours leave their unnamed namespace, and the two `static` go |
| `qloggingcategory.h` | the unnamed namespace stays only in files that define `QT_NO_DEBUG_OUTPUT`, `QT_NO_INFO_OUTPUT` or `QT_NO_WARNING_OUTPUT`, which is what it is for |
| `qcore_unix_p.h` | `qt_make_pollfd` is no longer `static` |
| `qlocking_p.h`, HarfBuzz's `config.h` | the unnamed namespaces go; we saw no clear gain from these two |

Second session of the same day, rows in turn ([`raw/qt-patch.txt`](raw/qt-patch.txt)); the first two application runs with everything on are from the first session:

| | Without | With |
|---|---|---|
| Widgets, baseline | 62.8 / 66.2 s, 6.66 / 6.69 GiB | 56.3 / 58.6 s, 6.11 / 6.12 GiB |
| Widgets, everything on | 30.1 / 31.6 s, 6.39 / 6.36 GiB | **21.4 / 22.3 s, 4.77 / 4.78 GiB** |
| Application, baseline | 129.9 / 127.0 s, 14.84 / 14.82 GiB (first session) | 112.7 / 116.6 s, 14.26 / 14.24 GiB |
| Application, everything on | 75.0 / 74.7 / 72.8 s, 12.9 GiB | **51.2 / 52.1 / 52.9 s, 10.3 GiB** |

- The 189 test programs pass with both compilers, and g++ compiles the changed headers without a new warning.
- It is not part of the default, so that the other rows stay comparable, and it has not been proposed to Qt. The headers were not timed one by one.
- **An edit that looks as good and is wrong:** `UniqueType` in `qobject_impl.h` is in an unnamed namespace so that each file judges for itself whether a signal's argument type is complete.
  By re-read tokens it was the largest item. Shared between files, a small program built with the baseline was told that a type is incomplete in the very file that defines it. Leaving it alone costs the application nothing we could measure.
- That small program also shows a fault of the release: if an earlier file defines the type, a later file that only declares it sees it as complete. This is [#1062](https://github.com/rysana-os/ftlc/issues/1062).
- What the application still reads again is mostly generated Wayland headers and a header of our own.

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
- QtCore's 19 tests with the six changed headers.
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
