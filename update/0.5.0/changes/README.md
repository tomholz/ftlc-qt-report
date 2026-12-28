# Our speed and memory changes on ftlc 0.5.0: what still matters

Part of the [0.5.0 update](../README.md). `<qt>` is this project's working folder (not published; `work/` folders are local builds); other paths are relative to this one. **Baseline** means a release plus our correctness fixes (the released compilers do not build these programs).
**Application**: 993 C and C++ files plus 1,153 precompiled objects, one command, `-O3`. **Widgets**: a small Qt Widgets program, 664 files. Everything is *measured* on 2026-12-28 unless marked otherwise.

## Result

**Every change but one is still needed on 0.5.0, and together they save more than on 0.4.28: 139 to 36 s and 145 to 33 s in two rounds, with peak memory 15.6 to 9.7 GiB.**
One change alone, the header memo, halves the build time.

Application, 0.5.0, two rounds (`a / b`), all rows in one session:

| 0.5.0 | wall, s | read, s | analyse, s | back end, s | peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| baseline | 139.4 / 145.0 (a) | 36.1 / 39.2 | 89.8 / 92.3 | 10.0 / 9.9 | 15.56 / 15.56 | 1051 / 1051 |
| + speed changes | 55.4 / 56.1 | 7.3 / 7.7 | 34.7 / 35.0 | 9.9 / 10.0 | 13.98 / 13.96 | 579 / 579 |
| + delayed function bodies | 49.6 / 49.1 | 7.7 / 7.7 | 28.9 / 28.8 | 9.6 / 9.5 | 13.08 / 13.08 | 505 / 505 |
| + `co_await` repair, two template changes | 42.0 / 41.2 | 7.5 / 6.9 | 21.5 / 21.7 | 9.5 / 9.5 | 12.86 / 12.85 | 438 / 438 |
| + three memory changes = **everything on** | **36.2 / 33.3** | 7.0 / 6.9 | 20.4 / 18.5 | 5.9 / 5.4 | **9.72 / 9.70** | 407 / 407 |
| **everything on except delayed bodies** | **40.5 / 39.6** | 7.1 / 6.5 | 24.6 / 24.0 | 6.0 / 5.8 | **10.10 / 10.11** | 444 / 444 |

(a) Two more baseline runs right after: 133.4 and 147.5 s. **The baseline's time varies by 14 s, so a saving below about 10 s cannot be read from its wall time.** Instructions and peak repeat to 0.3%.

The same ladder on 0.4.28, as published:

| 0.4.28 | wall, s | peak, GiB | 10^9 instructions |
|---|---|---|---|
| baseline | 104.1 / 105.1 | 18.41 / 18.39 | 835 / 835 |
| + speed changes | 54.7 / 54.7 | 17.26 / 17.26 | 584 / 584 |
| + delayed function bodies | 48.7 / 46.5 | 16.04 / 16.03 | 508 / 508 |
| + `co_await` repair, two template changes | 42.1 / 40.8 | 15.08 / 15.10 | 440 / 440 |
| everything on | 36.2 / 34.9 | 10.54 / 10.52 | 409 / 409 |
| everything on except delayed bodies | 41.2 / 41.4 | 11.12 / 11.07 | 445 / 445 |

- Rerun in today's session: 0.4.28 baseline 103.2 s (one run); 0.4.28 everything on 38.3 / 37.8 s, 10.52 GiB. That is 2 to 3 s slower than published.
- With everything on, 0.5.0 is therefore 2 to 4 s faster than 0.4.28 in the same session, and 0.8 GiB smaller. The regression of the 0.5.0 baseline is gone.

Widgets, same session:

| 0.5.0 | wall, s | read, s | analyse, s | peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|
| baseline | 55.6 / 52.1 | 20.8 / 19.0 | 30.6 / 29.2 | 6.47 / 6.46 | 498 / 498 |
| + speed changes | 14.6 / 14.1 | 1.2 / 1.1 | 9.7 / 9.4 | 4.53 / 4.55 | 174 / 174 |
| + delayed function bodies | 12.0 / 11.5 | 1.1 / 1.1 | 7.3 / 7.0 | 3.95 / 3.95 | 155 / 155 |
| + `co_await` repair, two template changes | 11.8 / 11.4 | 1.1 / 1.1 | 7.1 / 6.9 | 3.95 / 3.94 | 155 / 155 |
| everything on | 11.5 / 11.3 | 1.1 / 1.1 | 6.8 / 6.8 | 3.78 / 3.78 | 155 / 155 |
| everything on except delayed bodies | 14.3 / 13.9 | 1.1 / 1.1 | 9.4 / 9.1 | 4.03 / 4.03 | 175 / 175 |
| *0.4.28 everything on* | 12.8 / 12.7 | 1.2 / 1.2 | 7.7 / 7.7 | 4.14 / 4.15 | 158 / 158 |

Application, process size after each phase in MB (first run):

| | read | analysed | tokens freed | lowered | trees freed | optimised |
|---|---|---|---|---|---|---|
| 0.5.0 baseline | 4886 | 15107 | 11711 | **15907** | 8249 | 13976 |
| + speed changes | 2427 | 11655 | 10117 | **14290** | 7560 | 13237 |
| + delayed function bodies | 2426 | 10775 | 9237 | **13263** | 7179 | 12647 |
| + `co_await` repair, two template changes | 2426 | 9980 | 8525 | **12545** | 6931 | 12426 |
| everything on | 2434 | 8347 | 6892 | 7444 | 5028 | **9330** |
| everything on except delayed bodies | 2446 | 9119 | 7664 | 7920 | 5307 | **9703** |

All phases of all rows: `raw/tables.md`.

## Each change

### Alone on the whole application
Compare with the four 0.5.0 baseline runs: 133.4 to 147.5 s, 15.54 to 15.58 GiB, 1051 x 10^9 instructions. Two runs each.

| Change (issue) | 0.4.28, published | 0.5.0: wall, s | 0.5.0: peak, GiB | 0.5.0: 10^9 instr. | Saves on 0.5.0 | Status |
|---|---|---|---|---|---|---|
| Header memo (#386, #388, #389, #868) | Widgets: 10 s, 0.2 GiB | **68.1 / 68.4** | 14.78 / 14.80 | 702 | 65 to 79 s, 0.8 GiB | **needed, most important** |
| `co_await` repair (#864) | 16 s | **119.0 / 116.4** | 15.53 / 15.56 | 1056 | 14 to 31 s, about 28 s of it analysis | **needed** |
| Delayed function bodies | in the ladder: 6 to 8 s, 1.2 GiB | 130.6 / 130.9 | 13.77 / 13.77 | 885 | 11 to 18 s of analysis, 1.8 GiB | helps; hides errors |
| Operator index + result memo (#493) | Widgets: 5.5 and 3 s, each alone | 130.8 / 132.9 | 15.51 / 15.49 | 923 | 9 to 17 s of analysis, no memory | needed; 0.5.0 does part of it |
| Thunk sharing | 8 s, 3.2 GiB | 142.5 / 142.3 | **13.97 / 13.97** | 1018 | 1.6 GiB, 3.6 s in the back end; no wall time visible | needed |
| Drop initialiser nodes | 0.6 GiB | 144.4 / 147.5 | 14.91 / 14.91 | 1054 | 0.6 GiB | needed |
| Free trees while lowering | 2.3 GiB | 148.5 / 173.1 (b) | 15.11 / 15.11 | 1056 | 0.45 GiB alone, costs 1 s (c) | needed with the others |
| `auto` variable template memo (#863) | 5 to 6 s, 0.6 GiB | 149.8 / 139.8 | 15.12 / 15.13 | 959 | 0.4 GiB, 9% of instructions; time not resolved | needed |
| Pack element (#865) | 0.3 GiB | 142.7 / 145.2 | 15.31 / 15.31 | 1043 | 0.25 GiB | needed |
| all switches off | | 148.0 (one run) | 15.54 | 1053 | nothing, as intended | |

(b) Reading took 66 s in the second run instead of about 40. The change does nothing in that phase, so this was a disturbance of unknown origin.
(c) It removes 4.2 GB at the end of lowering, but on 0.5.0 the end of analysis is nearly as high and becomes the peak. The three memory changes together save 3.1 GiB and 6 to 8 s on top of the others.

### Alone on Widgets: the small speed changes (one run each)
Baseline 55.6 / 52.1 s, 6.47 GiB, 498 x 10^9 instructions. Times are within the noise.

| Change | 0.4.28, published | 0.5.0 | Status |
|---|---|---|---|
| Friend access (#867) | -2.8% instructions | 488, -2% | needed, 5 lines |
| Virtual dispatcher cases (#391) | 0.5 GiB | 6.05 GiB, saves 0.4 | needed |
| Wide dispatcher once (#866) | -1.7% instructions | 494, -0.9% | small, 4 lines |
| Hidden friends | -4.7% instructions | 480, -3.6% | adds nothing once the operator index is in (*measured on 0.4.28 only*) |
| Lazy link key | nothing | 499, nothing | works, but not worth taking for these programs |
| **Signature hash** | -0.6% instructions | - | **dropped: done in 0.5.0** (`OverloadIndex` in `src/front/sema_overload.cpp`) |

### What 0.5.0 already does
- **Signature hash:** 12,000 overloads of one name take 1.23 s on 0.4.28 and 0.02 s on 0.5.0. No other change became unnecessary.
- **Operator lookup:** 0.5.0's own index (`overload_index_`) serves operands without classes. Ours serves the rest.
- The small examples of the open issues still show their cost on released 0.5.0 (two runs agree within 3%, `raw/checks3.txt`):

| Example | released 0.4.28 | released 0.5.0 | 0.5.0 with our change |
|---|---|---|---|
| 800 classes with `operator co_await` (#864) | 7.7 s | 7.5 to 7.7 s | 0.08 s |
| `auto` variable template, recursion (#863) | 0.96 s, 834 MB | 0.6 s, 737 MB | 0.01 s, 50 MB |
| `auto` variable template, member count (#863) | "token stream capacity exceeded" | the same error | builds |
| `__type_pack_element`, 400 types (#865) | 1.7 s, 1031 MB | 1.8 s, 982 MB | 0.07 s, 60 MB |

## The header memo: reuse without wrong results
0.4.28 lost macros or shared per-file variables between files. 0.5.0 answers this partly by reading more headers again. The memo (`patches/02-header-memo.patch`) stores, for each read of a header,
the ordered list of macros it asked for, changed, and files it included, and replays that list at the next `#include`. New for 0.5.0:
- a header with a changeable `static` variable is still read by every file, but the headers around it stay reusable;
- a header with internal functions or constants is reused only where the headers inside it are the same reads as before;
- an unnamed namespace with only types, constants and functions without changeable state no longer prevents reuse.

Widgets reads 1,606 headers instead of 15,045 (counted with the memo as it was just before its last small change; instructions differ by 0.3%).

| Check against g++ | released 0.5.0 | 0.5.0 baseline | memo, everything on, and without delayed bodies |
|---|---|---|---|
| Examples of #386, #388 (first of two), #389 | **wrong** | **wrong** | right |
| Example of #390, second of #388 | right | right | right |
| Include cycle | wrong | right (our fix) | right |
| 2,703 generated programs with per-file state (3 seeds, `scripts/fuzz_static.py`) | **491 wrong**, 238 of them rejected | 489 wrong, 237 rejected | **0 wrong** |
| 1,000 generated programs for #190 | not run | 0 wrong | 0 wrong |

- **#388 is only half repaired in 0.5.0.** The example at the top of the issue still prints 6 instead of 100. This corrects the first version of [`../baseline/README.md`](../baseline/README.md), which listed #388 as fixed.
- Most generated failures need `#if 0` before an include guard (#386). Without that form 8 of 889 are wrong with released 0.5.0, 7 of them silently (`scripts/fuzz_noif0.py`, `raw/fuzz-static-noif0.txt`; rerun after this page was written, which first said 7).
- Two small new examples that worked on 0.4.28 and fail on released 0.5.0 (`repro/run.sh`): `guard-after-if0` prints 3 instead of 1; `cycle-if0` is rejected as ambiguous.

**What the memo does not solve:**
- **Wrong code in 0.4.28, 0.5.0 and all our compilers:** a header has a `static` function that calls a function the source file defined before the `#include`. If two files define it differently, both use the first file's
  (`repro/file-static`, `file-type`, `option-static`: g++ `102 9`, ftlc `102 102`). With delayed bodies `option-static` gives `9 9`, also wrong. A comment on #90 of 2026-12-27 by another user reports the same with a `typedef` before the `#include`. The generator does not produce this form.
- If a header inside a stored one must be read, the stored one is read again as a whole. `baseline/repro/header-reuse` (200 files) stays at 0.37 s and 635 MB with the memo, against 0.02 s and 72 MB without the `static` line.
  Reading only the inner header and continuing the replay should fix this (*not tried*).
- Headers of C files and headers without a guard are not stored.

## Checks

| Check | all off | everything on | everything on except delayed bodies |
|---|---|---|---|
| 19 QtCore tests against g++ builds | 19 same | 19 same | 19 same |
| Same program files as the 0.5.0 baseline | QtCore tests and Widgets: every byte; application: 5 bytes differ (d) | no, by design | no, by design |
| Widgets prints the baseline's two lines | yes | yes | yes |
| The application's own tests, no network | not run | 189 of 189, 3,424 checks | 189 of 189, 3,424 checks |
| Application starts, no network, runs 10 s | not run | yes | yes |
| Picture of its first window against the baseline's | not run | same file | same file |
| 23 builds of small programs that caught earlier mistakes of delayed bodies | not run | 20 same, 3 same lines in another order (e) | the same as left |
| Empty source file together with a C object | not run | builds and runs | not run |

(d) We take this to be the embedded build time, as on 0.4.28; not traced. (e) The baseline does the same.

- The fault of the published 0.4.28 combined patch (`FTLC_TAIL: an empty file`) still reproduces there. It is gone here because the part that caused it, never proposed, was not carried over.
- The steps in between and each change alone: Widgets was run and prints the right lines; the application was only built.
- **Not checked:** ftlc's own tests, other targets, debug builds, HTTPS, anything after the login window.

## Where the 0.5.0 baseline's time goes
One sampled Widgets build each, user time of the main thread (`scripts/profile.sh`, `raw/prof-*.txt`):

| | 0.4.28 baseline | 0.5.0 baseline | 0.5.0, memo only |
|---|---|---|---|
| reading | 4.5 s | **13.8 s** | 0.6 s |
| of it `Preprocessor::note_dep` | 2.2 s | **7.8 s** | not among the top functions |
| analysis | 20.6 s | **28.0 s** | 14.6 s |

**"The extra time is headers being read again" is right about the cause but not about the work.** The time does not go into lexing text:
- **Reading:** 56% is `src/front/preprocess.cpp:Preprocessor::note_dep`, called from `share_read`: when a stored header is reused, each macro it depends on is noted again for the headers being read around it. More open headers mean more notes (#393).
  Next are `read_before` (1.0 s, new in 0.5.0), `~OpenRead` (0.8 s) and `shared_include` (0.7 s). `Ftl::lex` itself takes 0.1 s.
- The phase takes 19 to 21 s of wall time. The rest is not in the samples, which cover user time only; page faults for the additional 1.2 GB are the likely reason (*estimated*).
- **Analysis:** the repeated declarations are analysed again, and operator lookup walks them. Largest: `src/front/sema_overload.cpp`: `Parser::deleted_operator_check` 2.9 s, `adl_cands` 2.3 s, `user_operator_found` with its lambda 2.3 s. Operator lookup including callees is 61%.
- With everything on except delayed bodies, reading is 0.6 s and analysis 8.7 s, and no function has more than 4% of the analysis.

## What we would do next
1. Take the header memo, or at least make `note_dep` cheap and repair #386, #388 and #389.
2. Take the `co_await` repair (14 lines), thunk sharing and the operator index.
3. Decide about `file-static`: a header with internal functions must not be reused if a name it uses means something else in the new file.

## Compilers, patches, scripts

| What | Where |
|---|---|
| Compiler with all switches | `work/n/amemo/build/ftlc` |
| The same plus pack element (library source, no switch); used for "everything on" | `work/n/pack/build/ftlc` |
| One patch per change, in order; the three memory changes share one | `patches/01-*` to `14-*` |
| All in one, with and without pack element | `patches/everything-0.5.0.patch` (+1641 -122), `patches/all-with-switches.patch` |
| Switches of every row | `scripts/sw.sh` |

- The patches apply with `patch -p1 -F0` on 0.5.0 plus [`../baseline/patches/baseline-0.5.0.patch`](../baseline/patches/baseline-0.5.0.patch), and give exactly the measured source (`scripts/mkpatches.sh`; `all-with-switches.patch` checked the same way by hand).
- All switches are off by default. **Pack element has none**: a compiler with that patch always has it.
- Not carried over: the back-end level switch, the measuring code, and the parts we never proposed. Patch 07 of the old series is in the baseline.
- Conditions: application on 24 CPUs, 12 back-end threads, 19,500 MB cap; Widgets on CPUs 0-7, 6 threads, 8 GB cap; no swap, no ftlc cache, one build at a time, load below 3 (`scripts/run.sh`, `session.sh`, `session2.sh`).
- Earlier runs, made before the last change to the memo, are not published. All results above are from the final compilers, except the header count as noted. `work/` is not for publication.
