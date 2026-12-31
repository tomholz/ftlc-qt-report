# The same builds with ftlc 0.5.0

Measured on 2026-12-28, the day 0.5.0 came out, on the machine and with the commands of the [original report](../../history/0.4.28.md).
The original report stays pinned to 0.4.28; this page says what the release changed for this workload.
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes, carried over to 0.5.0.
For 0.5.4 and 0.5.5 see [`../0.5.5/`](../0.5.5/README.md).

**This page is a record (since 2026-12-29).** Only the latest release is maintained. The kit patches for 0.5.0 to 0.5.3 that this
page names are no longer in `kit/patches/`: they are in the tag [`with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases/kit/patches), together with the
kit script that used them. They contain the first version of our fix for #119, which rejects valid programs
([`../0.5.5/fix119/`](../0.5.5/fix119/README.md)).

## In short

- **Released 0.5.0 still cannot build either workload**, and needs the same fixes as 0.4.28 plus one new one (#885). The Widgets program stops with 403 errors (0.4.28: 283); the causes are the same, in more places.
- **The 0.5.0 baseline is slower and smaller:** the whole application takes 133 to 148 s instead of 103 to 106 s, and peaks at 15.6 GiB instead of 18.4 GiB.
  The time is in the released compiler, not in our fixes: it reuses far fewer headers (#890). The memory is the smaller syntax-tree records of 0.5.0.
- **With our changes carried over, 0.5.0 builds the application in 33 to 36 s with a peak of 9.7 GiB.** That is as fast as 0.4.28 with the same changes and 0.8 GiB smaller.
- **Of our changes, 0.5.0 made one unnecessary** (the hash for exact signature matches). All others still save what they saved, and the header memo saves much more: alone it takes the application from about 140 s to 68 s.
- **None of the cost issues #862 to #869 changed.** #493 (operator lookup) is 2.5 to 4.5 times faster in its example but still grows with the number of declared operators.
  #390 is fixed; #388 is fixed for its second example only.

## 0.5.1 and 0.5.2

Both came out on the same day, after the measurements on this page. Checked with their released binaries and sources ([`later-releases/`](later-releases/)):

- **0.5.1** differs from 0.5.0 in two source lines (the fixes for #880 and #881). Every issue example behaves as on 0.5.0, and the 0.5.0 patches apply unchanged.
- **0.5.2** repairs the examples of **#169** and **#211**, two of the fixes in our baseline. Every other example behaves as on 0.5.0, among them #862 to #869, #386, #389, the first example of #388, #885, #890 (`src/front/preprocess.cpp` is the same file in all three releases) and the limit of #202.
- **The Widgets program with 0.5.2**, one run each: the released compiler stops with the same 403 errors; with **five fixes** (the six without #211) it builds and prints its two lines; baseline 56.5 s and 6.48 GiB; everything on 12.0 s and 3.77 GiB.
  In the same session the 0.5.0 baseline took 55.8 s and 6.47 GiB. So for this program 0.5.2 costs what 0.5.0 costs.
- **The patches for 0.5.2** are the 0.5.0 ones without the hunks for #169 and #211 ([`kit/patches/` of the tag `with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases/kit/patches) `baseline-0.5.2.patch`, `six-fixes-0.5.2.patch`); `everything-on-baseline-0.5.0.patch` applies on top unchanged. `kit/build_compilers.sh` takes the source of any of the three releases.
- **Not done on 0.5.1 or 0.5.2:** the whole application, the QtCore tests, the application's tests. The first hunk of the #169 patch (a helper that is now unused) is still in `baseline-0.5.2.patch`.

## 0.5.3

Released later the same day (2026-12-28 22:11 UTC). Checked the same way, against 0.5.2:

- **0.5.3 has four of our speed changes itself**, in nearly the code of the reference patches in the issues: #864 (`operator co_await`), #863 (`constexpr auto` variable templates), #867 (friend access check) and #869 (enum scan). It also repairs the examples of **#862** and **#404**. None of the six issues was closed; we commented on each with 0.5.2 beside 0.5.3.

  | Example | 0.5.2 | 0.5.3 |
  |---|---|---|
  | #864, 800 `operator co_await` | 7.77 s | 0.08 s |
  | #863, chain of 400 | 0.61 s, 732 MB | 0.01 s, 30 MB |
  | #867, 12,000 classes | 75 s | 1.13 s (what is left is the operator lookup of #493) |
  | #869, 16,000 enums | 10.0 s | 0.06 s |

- **Unchanged:** #865, #866, #868, the example in our comment on #391, #885, #890, the examples in our comment on #386, the limit of #202, and all 18 reproducers of what Qt needs.
- **The Widgets program with 0.5.3:** the released compiler stops with the same 403 errors. With the kit: `sixfix` 54.2 s and 8.84 GiB; baseline 59.8 / 57.4 s and 6.44 / 6.47 GiB; everything on 13.3 / 12.4 s and 3.79 / 3.77 GiB; all print the two lines. Other builds were running. In two alternating pairs the 0.5.2 baseline took 56.9 and 58.8 s and the 0.5.3 baseline 62.8 and 58.4 s; everything on with 0.5.2 took 12.7 s in the same session. So for this program 0.5.3 costs what 0.5.2 costs: the four changes it took over are small ones for Qt.
- **The patches for 0.5.3:** `baseline-0.5.2.patch` and `six-fixes-0.5.2.patch` apply unchanged. `everything-on-baseline-0.5.3.patch` is the 0.5.0 one without the seven hunks that 0.5.3 has itself; the switches `FTLC_FAST_COAWAIT`, `FTLC_AUTO_MEMO` and `FTLC_FAST_ACCESS` do nothing there. `kit/build_compilers.sh` takes the 0.5.3 source; its baseline and everything compilers are byte for byte the ones measured here.
- **Not done on 0.5.3:** the whole application, the QtCore tests, the application's tests.

In `RECHECK-0.5.2-to-0.5.3.md` the marks on #865, #866 and the #391 example are timing noise from other builds; the second run of the issue examples (`...-issues-second-run.md`) shows them equal.

The marks in the two older `RECHECK` files there are timing noise from other builds running at the same time: every first output line is the same.

## Result

Whole application, two runs each. The 0.5.0 rows are from one session; the 0.4.28 columns are the published table.

| | 0.4.28: wall | 0.4.28: peak | 0.5.0: wall | 0.5.0: analysis | 0.5.0: peak |
|---|---|---|---|---|---|
| Baseline | 104.1 / 105.1 s | 18.4 GiB | 139.4 / 145.0 s | 89.8 / 92.3 s | 15.6 GiB |
| + the front-end and dispatcher changes | 54.7 / 54.7 s | 17.3 GiB | 55.4 / 56.1 s | 34.7 / 35.0 s | 14.0 GiB |
| + delayed function bodies | 48.7 / 46.5 s | 16.0 GiB | 49.6 / 49.1 s | 28.9 / 28.8 s | 13.1 GiB |
| + `co_await` repair and two template changes | 42.1 / 40.8 s | 15.1 GiB | 42.0 / 41.2 s | 21.5 / 21.7 s | 12.9 GiB |
| + three memory changes: **everything on** | 36.2 / 34.9 s | 10.5 GiB | **36.2 / 33.3 s** | 20.4 / 18.5 s | **9.7 GiB** |
| **Everything on except delayed function bodies** | 41.2 / 41.4 s | 11.1 GiB | **40.5 / 39.6 s** | 24.6 / 24.0 s | **10.1 GiB** |

- **Run again in the session of the 0.5.0 rows,** 0.4.28 took 103.2 s for the baseline (one run) and 38.3 / 37.8 s with 10.5 GiB for everything on. So in one session 0.5.0 with everything on is 2 to 4 s faster than 0.4.28 with everything on.
- **The 0.5.0 baseline's time varies more than the others:** four runs took 133.4, 139.4, 145.0 and 147.5 s. Instruction counts (1,051 x 10^9) and peak memory repeat to 0.3%. A saving below about 10 s cannot be read from the baseline's wall time.
- **Widgets program:** 0.5.0 baseline 55.6 / 52.1 s and 6.47 GiB (0.4.28: 34 s, 6.2 GiB); everything on 11.5 / 11.3 s and 3.78 GiB (0.4.28 in the same session: 12.8 / 12.7 s, 4.14 GiB).
- Both headline builds pass the same checks as on 0.4.28 (see "Checks").

All rows with every phase: [`changes/raw/tables.md`](changes/raw/tables.md). Baselines of both releases run in turn: [`baseline/README.md`](baseline/README.md).

## What 0.5.0 changed for this workload

| | 0.4.28 | 0.5.0 | Where |
|---|---|---|---|
| Widgets program, released compiler | 283 errors | 403 errors, the same causes (mostly #116: a `static` function counted twice when its header is read again) | [`RECHECK.md`](RECHECK.md) part 5 |
| Fixes the Widgets program needs | 6 | the same 6 | [`baseline/`](baseline/README.md) |
| Fixes the application needs | all of our correctness fixes | the same, plus one for #885 (found on 0.5.0; the small example is wrong on 0.4.28 too) | [`baseline/`](baseline/README.md) |
| Header reads in the Widgets program (baseline) | not counted; 6,284 on 0.5.0 with its new conditions switched off | 15,045 | [#890](https://github.com/rysana-os/ftlc/issues/890) |
| Process size after reading, application baseline | 3,276 MB | 4,869 MB | [`baseline/`](baseline/README.md) |
| Peak, application baseline | 18.4 GiB | 15.6 GiB | [`baseline/`](baseline/README.md) |
| Size of `Func` / `StructDef` / `Var` / `Type` records | 432 / 856 / 176 / 160 bytes | 264 / 480 / 96 / 96 bytes | [`baseline/`](baseline/README.md) |
| Example of #493 with 1,600 operators | 1.17 s | 0.26 s (with 3,200: 2.35 s and 0.88 s) | [`RECHECK.md`](RECHECK.md) part 4 |
| 12,000 overloads of one name | 1.23 s | 0.02 s: our signature hash is no longer needed | [`changes/`](changes/README.md) |
| Examples of #862 to #869 and of our comments on #391, #393 | | unchanged, except that the recursion example of #863 went from 0.96 s to 0.60 s | [`RECHECK.md`](RECHECK.md) part 1 |
| Wrong results from header reuse | #386, #388, #389, #390 | #390 and the second example of #388 are right; #386, #389 and the first example of #388 are still wrong | below |
| Largest member count that compiles in the example of #202 | 81 | 73 | comment on #202 |
| C headers example (text 86 in [`issues/`](../../issues/), not posted) | 358 MB | 571 MB | [`RECHECK.md`](RECHECK.md) part 1 |
| The 18 reproducers for what Qt needs | | all unchanged | [`RECHECK.md`](RECHECK.md) part 2 |

## Each of our changes on 0.5.0

Alone on the whole application, two runs each, against the four baseline runs (133 to 148 s, 15.56 GiB, 1,051 x 10^9 instructions).

| Change | Wall, s | Peak, GiB | 10^9 instructions | Saves on 0.5.0 | On 0.4.28 it saved |
|---|---|---|---|---|---|
| Header memo (repairs #386, #388, #389 as well) | 68.1 / 68.4 | 14.8 | 702 | 65 to 79 s, 0.8 GiB | Widgets: 10 s (not measured alone on the application) |
| `co_await` repair (#864) | 119.0 / 116.4 | 15.5 | 1,056 | 14 to 31 s; analysis is 28 s shorter | 16 s |
| Delayed function bodies | 130.6 / 130.9 | 13.8 | 885 | analysis is 15 s shorter, 1.8 GiB | 6 to 8 s, 1.2 GiB (on top of other changes) |
| Operator index and result memo (#493) | 130.8 / 132.9 | 15.5 | 923 | analysis is 13 s shorter | Widgets: 5.5 s and 3 s |
| Thunk sharing | 142.5 / 142.3 | 14.0 | 1,018 | 1.6 GiB; back end 3.6 s shorter, not visible in the wall time | 8 s, 3.2 GiB |
| Drop initialiser nodes | 144.4 / 147.5 | 14.9 | 1,054 | 0.6 GiB | 0.6 GiB |
| Free trees while lowering | 148.5 / 173.1 (a) | 15.1 | 1,056 | 0.45 GiB alone (b) | 2.3 GiB |
| `auto` variable template memo (#863) | 149.8 / 139.8 | 15.1 | 959 | 0.4 GiB, 9% of the instructions; time within the noise | 5 to 6 s, 0.6 GiB |
| Pack element (#865) | 142.7 / 145.2 | 15.3 | 1,043 | 0.25 GiB | 0.3 GiB |
| Signature hash | | | | dropped: 0.5.0 does it | 0.6% of the instructions |

(a) Reading took 66 s in the second run instead of about 40 s. The change does nothing in that phase; we do not know what disturbed it.
(b) It frees 4.2 GB at the end of lowering, but on 0.5.0 the end of analysis is nearly as high and becomes the peak. The three memory changes together save 3.1 GiB and 6 to 8 s on top of the others.

The small changes (friend access #867, dispatcher cases #391, wide dispatchers #866, hidden friends, link key) were measured alone on the Widgets program only, one run each: [`changes/README.md`](changes/README.md).

**0.5.0's own operator index** (`overload_index_`) serves operands that are not classes. Ours serves the rest, which is where this workload spends its time.

## Where the 0.5.0 baseline's time goes

One sampled Widgets build each, user time of the main thread ([`changes/raw/`](changes/raw/) `prof-*.txt`):

| | 0.4.28 baseline | 0.5.0 baseline | 0.5.0 with the header memo only |
|---|---|---|---|
| Reading | 4.5 s | 13.8 s | 0.6 s |
| of it `Preprocessor::note_dep` | 2.2 s | 7.8 s | not among the top functions |
| Analysis | 20.6 s | 28.0 s | 14.6 s |

- **The extra reading time is not lexing.** `Ftl::lex` takes 0.1 s. 56% of the reading phase is `Preprocessor::note_dep`, called from `share_read`:
  when a stored header is reused, each macro it depends on is noted again for every header that is open around it, and with more headers being read again, more are open (#393).
  After it come `read_before` (1.0 s, new in 0.5.0), `~OpenRead` (0.8 s) and `shared_include` (0.7 s).
- The reading phase takes 19 to 21 s of wall time. The part that is not in these samples is probably page faults for the 1.2 GB of additional tokens (estimated; the samples cover user time only).
- **Analysis grows because the declarations of headers read again are analysed again,** and operator lookup walks them: `deleted_operator_check` 2.9 s, `adl_cands` 2.3 s, `user_operator_found` 2.3 s. Operator lookup with what it calls is 61% of the analysis.

This refines #890, which says the header "is read again": that is the cause, but most of the time then goes into the bookkeeping for reuse and into analysing the repeated declarations, not into reading text.

## Header reuse: wrong results

Each row was checked against g++ 16.2.1 (`-std=c++23 -pedantic-errors`):

| | released 0.4.28 | released 0.5.0 | 0.5.0 baseline with the header memo |
|---|---|---|---|
| Example of #386 (`#if` block before the include guard) | wrong | wrong | right |
| First example of #388 | wrong | wrong | right |
| Second example of #388 | wrong | right | right |
| Example of #389 | wrong | wrong | right |
| Example of #390 | wrong | right | right |
| Include cycle around a `static` variable (#885) | wrong | wrong | right, by the three-line fix of #885, which the baseline has |
| [`changes/repro/guard-after-if0`](changes/repro/guard-after-if0): a `static` variable in a header with `#if 0` before its guard | right | **wrong: prints 3 instead of 1** | right |
| [`changes/repro/cycle-if0`](changes/repro/cycle-if0): the same in an include cycle | right | **rejected: "call to 'next' is ambiguous"** | right |
| [`changes/repro/file-static`](changes/repro/file-static), `file-type`, `option-static`: a header's `static` function uses a name that each file defines differently before the `#include` | wrong | wrong | **wrong** |
| 2,703 generated programs with per-file state, 3 seeds | not run | 491 wrong, 238 of them rejected and 253 silently | 0 wrong |

- **`guard-after-if0` and `cycle-if0` are new failures of 0.5.0** with the trigger of #386. Both are right without the two lines `#if 0` / `#endif`, and with the other file first. Qt's headers have this pattern (`#if 0`, a `#pragma`, `#endif` before the guard).
- **The `file-static` form is wrong in every compiler we have, ours included.** A comment on #90 of 2026-12-27 by another user reports it with a `typedef` before the `#include`. The memo does not repair it: a header with internal functions would have to be read again wherever a name it uses means something else.
- Most of the generated failures need `#if 0` before an include guard. Without that form 8 of 889 are wrong with released 0.5.0, 7 of them silently, and none with the memo ([`changes/raw/fuzz-static-noif0.txt`](changes/raw/fuzz-static-noif0.txt)).
- **The memo's limits:** if a header inside a stored one must be read, the whole stored header is read again, so the example of #890 gains nothing from it (0.37 s and 635 MB with and without). Headers of C files and headers without a guard are not stored.

Run them: `changes/repro/run.sh <compiler>...`; the generator is [`changes/scripts/fuzz_static.py`](changes/scripts/fuzz_static.py).

## Checks

The same checks as in the main report, with the same limits.

| Check | 0.5.0 baseline | everything on | everything on except delayed bodies |
|---|---|---|---|
| 19 QtCore tests against the g++ builds | 19 the same | 19 the same | 19 the same |
| Widgets program prints its two lines | yes | yes | yes |
| The application's own tests, no network | 189 of 189 programs, 3,424 checks | the same | the same |
| The application starts without network and runs 10 s | yes | yes | yes |
| Picture of its first window | same file as with the 0.4.28 baseline | same file as the baseline's | same file as the baseline's |
| 1,000 generated multi-file programs (#190) | 0 wrong | 0 wrong | 0 wrong |
| 23 builds of small programs that caught earlier mistakes of delayed bodies | | 20 the same as the baseline, 3 the same lines in another order (the baseline does that too) | the same |

- With all switches off, the patched compiler writes the same bytes as the baseline for the 19 QtCore tests and the Widgets program. The application's file differs in 5 bytes, which we take to be the embedded build time, as on 0.4.28 (not traced).
- **The fault of the published 0.4.28 combined patch** (`FTLC_TAIL: an empty file` for a source file of 0 bytes together with a C object) is not in the 0.5.0 patch: the part that caused it, which we never proposed, was not carried over.
- **Not checked:** ftlc's own tests, other targets, debug builds, HTTPS, anything after the login window.

## Corrections

- **"#388 is fixed in 0.5.0"** was in the first version of [`baseline/README.md`](baseline/README.md). Only its second example is; the one at the top of the issue still prints 6 instead of 100.
- **The 0.4.28 combined patch has the fault named above;** the main report's kit page says so.
- The carried-over baseline came from a three-way merge with 11 conflicts settled by hand. The parts that merged without conflict pass the checks but were not reviewed line by line.

## Build these compilers yourself

The kit of the tag [`with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases/kit) builds them from the 0.5.0 source and binary, and the Widgets program with them (the kit on the main branch takes 0.5.5 only):

```sh
kit/build_compilers.sh <ftlc 0.5.0 source> <ftlc 0.5.0 binary> compilers sixfix baseline everything
kit/build_widgets.py --ftlc compilers/baseline/build/ftlc --qtbase qtbase --work w
```

Switches for "everything on" (all are off by default; leave out `FTLC_LAZYALL=3` or set it to `2` for the row without delayed bodies):

```sh
export FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 \
  FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1
```

Run this way on 2026-12-28 (CPUs 0-7, two runs each): `sixfix` 53.9 / 53.3 s and 8.85 GiB, `baseline` 53.7 / 54.8 s and 6.45 GiB, `everything` with the switches 12.0 / 12.3 s and 3.79 GiB;
each program prints its two lines. The `baseline` and `everything` compilers built by the kit are byte for byte the ones measured above.

## Files

| Path | What |
|---|---|
| [`RECHECK.md`](RECHECK.md) | output of [`../recheck.py`](../recheck.py) with 0.4.28 and 0.5.0: every issue example, the reproducers, which patches still apply, the Widgets program with the released compiler |
| [`baseline/`](baseline/README.md) | the 0.5.0 baseline: what each workload needs, issue by issue, the header-reuse conditions one at a time, #885 |
| `baseline/patches/` | `baseline-0.5.0.patch`, `six-fixes-0.5.0.patch`, `include-cycle.patch`, one patch per issue; all against clean 0.5.0, `patch -p1 -F0` |
| [`changes/`](changes/README.md) | the speed and memory changes on 0.5.0: every row, each change alone, checks, profile |
| `changes/patches/` | `01-*` to `14-*`, one per change, in order on top of the baseline patch; `everything-0.5.0.patch` is all of them |
| `*/scripts/`, `*/raw/` | the scripts as we ran them (they expect our local build folders) and their output |
| `*/repro/` | small examples without Qt |
| `kit-run/` | output of the kit with the three 0.5.0 compilers, and their checksums |
| `later-releases/` | 0.5.1, 0.5.2 and 0.5.3: every issue example with each release, and the Widgets program with 0.5.2 and 0.5.3 |

The pack-element change (patch 14) has no switch: a compiler with that patch always has it.
