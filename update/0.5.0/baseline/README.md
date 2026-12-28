# ftlc 0.5.0 on the same Qt builds: a working baseline, and what changed against 0.4.28

Part of the [0.5.0 update](../README.md); written first, before the speed and memory changes were carried over ([`../changes/`](../changes/README.md)).
`<qt>` is the working folder of this project (not published; `work/` folders are local builds). "Released" is the ftlc binary as published. "Baseline" is a release plus our
correctness fixes. Every claim is marked *measured*, *estimated* or *not checked*. All paths without `<qt>` are relative to this folder.

## Result

**0.5.0 is slower and, on the whole application, smaller.** Two runs each (`a / b`), old and new in turn in one session on 2026-12-28, all *measured*:

| | wall, s | read, s | analyse, s | lower, s | optimise + generate, s | write, s | peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|---|---|
| **Whole application**, 0.4.28 baseline | 105.9 / 106.3 | 19.5 / 19.7 | 71.8 / 72.0 | 1.3 / 1.3 | 10.9 / 11.4 | 1.2 / 0.9 | 18.38 / 18.36 | 835 / 835 |
| **Whole application**, 0.5.0 baseline | **144.7 / 142.0** | 39.3 / 37.1 | 91.9 / 91.3 | 1.4 / 1.4 | 10.0 / 9.9 | 1.2 / 1.2 | **15.55 / 15.55** | 1051 / 1051 |
| **Widgets program**, 0.4.28 baseline | 34.1 / 34.0 | 6.7 / 6.3 | 22.7 / 23.0 | 0.3 / 0.3 | 3.7 / 3.7 | 0.2 / 0.2 | 6.18 / 6.19 | 328 / 328 |
| **Widgets program**, 0.5.0 baseline | **54.7 / 55.3** | 19.7 / 20.1 | 30.6 / 30.8 | 0.4 / 0.3 | 3.4 / 3.6 | 0.2 / 0.3 | 6.47 / 6.47 | 498 / 498 |

- Application: 35% more time, 15% less peak memory. Widgets: 61% more time, 5% more peak memory.
- **The extra time is in released 0.5.0, not in our fixes.** On the Widgets program the released binaries take 246 (0.4.28) and
  402 (0.5.0) x 10^9 instructions up to the point where they stop with errors (*measured*, one run each).
- **Cause: 0.5.0 reuses fewer headers.** Repairing wrong reuse (#390, and the second example of #388) added conditions under which a header is read again (section 4).
- Both workloads need fixes on 0.5.0 as before. None of our 0.4.28 fixes became unnecessary, and the application needs one more.

Process size after each phase, first run, MB = MiB (*measured*, `FTLC_MEMLOG=1`):

| | read | analysed | tokens freed | lowered | trees freed | optimised |
|---|---|---|---|---|---|---|
| Application, 0.4.28 baseline | 3276 | 16132 | 14055 | **18789** | 9078 | 15077 |
| Application, 0.5.0 baseline | 4869 | 15102 | 11706 | **15892** | 8233 | 13949 |
| Widgets, 0.4.28 baseline | 1427 | 6110 | 5355 | **6323** | 2694 | 4815 |
| Widgets, 0.5.0 baseline | 2634 | **6514** | 4897 | 5727 | 2650 | 4577 |

Conditions as in the published table: application on 24 CPUs, 12 back-end threads, cap 19,500 MB; Widgets on CPUs 0-7, 6 threads, cap 8 GB; no swap, no
ftlc cache, one build at a time, load below 3 (`scripts/run.sh`, `scripts/session.sh`; raw output in `raw/app`, `raw/widgets`, `raw/session.txt`).
The compilers are built from source by the released binary of their version, without the runtime cache the released binaries carry.

## 1. What each workload needs on 0.5.0

| Workload | Needs | Status |
|---|---|---|
| Qt Widgets program | the same **6 fixes**: #183, #119, #116, #116 second case, #125, #211 (`patches/six-fixes-0.5.0.patch`, +43 -10 lines) | *measured*: 0 errors, runs, prints its two lines |
| Whole application | `patches/baseline-0.5.0.patch` (+512 -114): all correctness fixes of the 0.4.28 baseline **plus one new fix**, `patches/include-cycle.patch` (+3 -2) | *measured*: builds and passes every check |

One of the six left out at a time (Widgets program, *measured*, `raw/six/`):

| Left out | #183 | #119 | #116 | #116 second case | #125 | #211 |
|---|---|---|---|---|---|---|
| Errors | 1 | 15 | 352 | 282 | 1 | 0, but the program crashes at start |

**Why released 0.5.0 shows 403 errors and 0.4.28 showed 283:** the same causes in more places. With the six fixes there are none left.
The increase is nearly all "call to ... is ambiguous", from #116: a `static` function is counted twice when its header is read again, and 0.5.0 reads more headers again.

The six-fix compiler peaks at 8.85 GiB on this program, so it does not fit the 8 GB cap used for the table.

**Smallest set for the application:** not known. With only the one-issue patches below, the application hits the 19,500 MB cap (*measured*, `raw/app-min.txt`),
so the memory parts of the baseline (#139, #151, #152, freeing the parser and the nodes of `requires` expressions) are still needed on this machine.
Whether the remaining parts are needed was not checked.

## 2. Issue by issue

Each patch is against the clean 0.5.0 source (`patch -p1 -F0`, checked). "Reproduces" and "fixed by the patch alone" were *measured* with the issue's own example
(`raw/issues-four-compilers.txt`, `raw/issues-single-patches.txt`), except where noted.

| Issue | Reproduces on released 0.5.0 | Patch alone repairs it | Change to the patch for 0.5.0 |
|---|---|---|---|
| #116, #116 second case, #119, #125, #138, #168, #183, #188, #211, #212, #213, #214 | yes | yes (the two cases of #116 each by its own patch, `raw/issue-116-repros.txt`) | none by hand |
| #169 | yes | yes | next to the new `put_text` |
| #184 | yes | yes | combined with a new condition in the same statement |
| #190 (corrected version) | yes | yes | follows the new `UnitReads` type; 0 of 1,000 generated programs wrong |
| #202 | yes | yes; also repairs the 0.5.0 regression in `48-requires-memory.md` ("token stream capacity exceeded") | keeps the new 4G token limit |
| #121/#147 | yes (a) | with the others (a) | none by hand |
| #122 | yes (a) | with the others (a) | follows `TArg::obj()`; replaces 0.5.0's own `subobject_text`, as on 0.4.28 |
| #203 | yes, as memory (a): 8.1 GB for one file, 2.6 GB with the fix | with the others (a) | none; the fast `scratch_release` is kept and is in the baseline patch only |
| #216, `const` array parameter (`67-const-array-param-template-alias.md`) | yes | in the baseline patch only | none by hand |
| #185 | no (already on 0.4.28) | - | the old part is still in the baseline patch, as on 0.4.28 |
| #115, #390 | **fixed in 0.5.0** | - | we never had a fix for them |
| #388 | **half fixed in 0.5.0**: the second example is right, the first still prints 6 instead of 100 (corrected after [`../changes/`](../changes/README.md) found it) | - | repaired by the header memo, as #386 and #389 |

(a) Tested on five of the application's JSON and OAuth files instead of the issue's example, with 12 fixes and one of them left out at a time (`scripts/appfiles.py`, `raw/app-files.txt`):
all 12: 0 of 5 fail. Without #121, 3 fail; without #122, 3; without #184, 2; without #202, 2 ("token stream capacity exceeded"); without #203, 0, but the memory above.

**The fast clean-up for #203 is still needed**: the code it belongs to is ours, not ftlc's. It frees expressions, so every parser table that holds expression pointers must be cleaned.
The members of `parser_impl.h` that hold `Expr*` are the same in 0.5.0 (checked by comparing the source).

## 3. Checks of the 0.5.0 baseline (all *measured*)

| Check | Result |
|---|---|
| 19 QtCore tests against the g++ builds | 19 the same |
| Widgets program | prints its two lines, exit 0 |
| The application's own tests, no network | 189 of 189 programs, 3,424 checks |
| The application starts, no network | still running after 10 s |
| Picture of its first window | same file as with the 0.4.28 baseline, both the published one and today's |
| 1,000 generated multi-file programs (#190) | 0 wrong |

- All of these, and the baseline column of the issue examples, were run with the final compiler. The one-issue compilers of section 2 do not contain the include-cycle fix.
- Not run: ftlc's own tests (not in the release), other targets, debug builds. HTTPS is not covered, and nothing after the login window.

## 4. New in 0.5.0

### Fewer headers are reused: the main cost
`src/front/preprocess.cpp`. 0.4.28 did not store a header for reuse if one with a non-const `static` variable or a `static` function without a body was read inside it. 0.5.0 adds:
- `own_of`, `own_hold`: a stored header that depends on an unshareable header is only reused where that one's guard is already defined;
- `plain_read`: a header without a guard that has internal names makes every header around it unshareable;
- `close_read`: the state is now taken from the tokens produced, and a header with internal functions that depends on an unshareable one is not shared;
- `read_before`: a check of macros defined before.

Header reads in the Widgets program (*measured* with the baseline before the include-cycle fix, whose reading memory is the same, and `raw/reuse/count-reads.patch`, one run each, `raw/reuse/`):

| Conditions left out | Header reads | Memory after reading | 10^9 instructions | Result |
|---|---|---|---|---|
| none | 15,045 | 2636 MB | 498 | builds |
| `read_before` | 15,036 | 2624 MB | 483 | builds |
| the internal-function test in `close_read` | 13,639 | 2243 MB | 464 | builds |
| `plain_read` making the headers around it unshareable | 14,611 | 2612 MB | 418 up to the errors | 8 errors |
| `own_hold` | 7,689 | 1786 MB | 274 up to the errors | 12 errors |
| all of these | 6,284 | 1419 MB | 249 up to the errors | 22 errors |

- With all of them out, memory after reading and instructions equal those of 0.4.28 (1427 MB; 246 up to its errors). So these conditions account for practically all of the extra work in this program (*estimated*, because those builds stop with errors). `own_hold` is the largest part.
- **They cannot simply be removed**: they prevent wrong programs. A narrower test might do, for example only when the outer header uses a name the inner one declares `static` (*not tried*).
- Read most often: `qlist.h` 596 times, `qobject.h` 552, `qstring.h` 524. Starting points are `qnumeric_p.h`, `qloggingcategory.h` and `qobject_impl.h` (no guard, unnamed namespace).
- For the application the split was not measured; memory after reading grows alike, from 3276 to 4869 MB.

**Reproducer without Qt** (`repro/header-reuse/run.sh <compiler>...`, `raw/header-reuse.txt`): 200 files include a header with 2,000 small functions, which includes a header with one line, `static void unused_helper();`.

| | 0.4.28 | 0.5.0 |
|---|---|---|
| with `static` | 0.07 s, 45 MB | **1.0 s, 623 MB** |
| without `static` | 0.05 s, 45 MB | 0.04 s, 40 MB |

This is #868 with a much larger effect. In 0.4.28 the first file's order of includes decided whether the large header was reused.

### Wrong code, and a build failure: include cycles escape the new conditions
`repro/include-cycle/run.sh <compiler>...` (three headers in a cycle around one with a `static` variable, two source files): **g++ prints 1; released 0.4.28 and 0.5.0 print 3, without a message.** `g++ -std=c++23 -pedantic-errors` accepts it. Filed as #885.

- **Cause:** `Preprocessor::close_read` works out which unshareable headers a header depends on only if that header is itself kept. In a cycle the inner header is not kept but the outer one is, so the outer one loses the dependency and is reused where it must not be.
- **Fix:** `patches/include-cycle.patch`. The application's build time was only measured with it.
- **In the application** it stops the build with one error, `qobject_impl.h:39: 'UniqueType' does not name a type`: `qcorotask.h` and `waitfor.h` include each other, so a file got `qobject.h` from a stored read without `qobject_impl.h`. The error form has no small reproducer.

### Smaller records
Sizes in bytes on x64 (*measured* with `sizeof`; `src/front/ast.h`: bit fields, unions, `ThinVec`, `RareBox`):

| | `Func` | `StructDef` | `Var` | `Type` | `Stmt` | `Expr` | `Token` |
|---|---|---|---|---|---|---|---|
| 0.4.28 | 432 | 856 | 176 | 160 | 56 | 64 | 24 |
| 0.5.0 | 264 | 480 | 96 | 96 | 48 | 64 | 24 |

This is the likely reason why the application's peak falls although far more tokens are kept (*estimated*). In Widgets the extra tokens outweigh it, and the peak moves from lowering to the end of analysis.

### Operator lookup
The example of #493 is 4 times faster (1.16 to 0.26 s). Analysis of both workloads is still slower overall; how much the lookup saves there was not measured.
In a profile of the 0.5.0 Widgets build `Preprocessor::note_dep` (#393) is the largest single function with 11% of all samples.

## 5. For whoever ports the speed and memory changes

| What | Where |
|---|---|
| 0.5.0 baseline source | `work/base/src` (local): clean 0.5.0 plus `patches/baseline-0.5.0.patch` |
| 0.5.0 baseline compiler | `work/base/build/ftlc` (local) |
| Build a tree (2 s) | `scripts/build.sh <absolute path of a folder that has src/>` |
| Measure | add a row to `scripts/sw.sh`, then `scripts/run.sh app|widgets <round> <row>` |
| Check | `scripts/checks.sh` (all), `scripts/verify.sh <row>`, `scripts/start.sh <row>` |

**A three-way merge carries most of the work over.** `scripts/merge-next.sh <new folder>` merges the whole "everything" tree of 0.4.28 into this baseline and leaves **27 conflicts in 9 files**
(`raw/next-merge.txt`, result in `work/next-merge`): `preprocess.cpp` 10, `sema_overload.cpp` 4, `parser_impl.h` 4, two each in `include_expand.cpp`, `lexer.cpp`, `types.cpp`,
one each in `codegen.cpp`, `main.cpp`, `sema_consteval.cpp`. Nothing of it was compiled. `pack-element` is not included.

Where our fixes and those changes touch the same code:
- **Header memo (04) and `preprocess.cpp`:** `have_read`, `open_read`, `note_unit_reads` (#190) and `close_read` (include cycle). The memo decides about reuse itself, so it must also respect the new conditions above. It should also be worth more than on 0.4.28, because it avoids lexing exactly these repeated reads (*not tried*).
- **Delayed bodies (14) and #190:** the same condition in `sema_templates.cpp:Parser::deduce`; keep both, as on 0.4.28.
- **Thunk sharing and memory changes:** `sema_funcptr.cpp`, where `fp_table` is now `rare.own().fp_table`.

## 6. Open points
- The smallest set of fixes for the application.
- How the extra time of the application splits over the new reuse conditions.
- The baseline was carried over by a three-way merge: 11 conflicts, settled by hand (`scripts/resolve.py`). The parts that merged without conflict pass the checks but were not reviewed one by one.

## Files
`patches/` (one per issue, the six together, the baseline, the include-cycle fix), `scripts/`, `repro/`, `raw/`. `raw/before-cycle-fix` holds the first session, in which the application failed;
`raw/widgets-exploratory` the released binaries. `work/` is not for publication. `scripts/merge3.sh` and `scripts/resolve.py` show how the patches were carried over.
