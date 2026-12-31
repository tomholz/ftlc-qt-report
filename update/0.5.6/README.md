# The same builds with ftlc 0.5.6

Measured on 2026-12-30, the day 0.5.6 came out (07:48 UTC), on the machine and with the commands of the [original report](../../history/0.4.28.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The 0.5.5 rows were run again in the same session. The earlier releases are in [`../0.5.5/`](../0.5.5/README.md) and [`../0.5.0/`](../0.5.0/README.md).

**From this release on, the kit and the patches are for 0.5.6 only.** The 0.5.5 patches are in the tag
[`with-0.5.5`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.5/kit/patches) and are not maintained.

## In short

- **0.5.6 is a small release for this workload: the Qt builds cost what they cost on 0.5.5.** Widgets program, baseline: 82.9 / 82.8 s (0.5.5: 85.2 / 83.4 s). Whole application, baseline: 215.3 / 221.3 s and 15.2 GiB (0.5.5: 219.8 / 227.4 s). With everything on: Widgets 13.5 / 13.2 s and 3.7 GiB, application 38.7 / 40.3 s and 9.7 GiB (0.5.5: 39.2 / 40.1 s).
- **It repairs #1040**, with the line we proposed. Our other 0.5.5 regressions are still there (#1082, #1083), and so is the loop of #1089 that makes the baseline slow.
- **Released 0.5.6 still cannot build the Widgets program: 402 errors** (0.5.5: 459). It needs four fixes, the five of 0.5.5 without #1040.
- **0.5.6 makes the iterators of `std::vector` and `std::string` class types, and that brought two new problems:**
  - **#1660:** `C::const_iterator{}` for an alias `C` of a `std::vector` is rejected. Qt's test library has that form, so the application's test programs did not build. The cause is older (a class type named through a vector alias, 0.5.4 and 0.5.5 too); filed with a change of 14 lines, which is now in the baseline.
  - **#1661:** comparing two vector iterators costs time in proportion to the number of vector types in the program: a file with 16,000 of them takes 11.6 s instead of 0.04 s. The Qt builds do not show it. Filed with the cause, without a change.
- **All checks pass with the 0.5.6 baseline and with everything on:** the Widgets program, 19 QtCore tests, the application's 189 test programs (3,424 checks), and the start without network.
- **The port took two conflicts.** 71 files of the release differ from 0.5.5, with about 3,700 changed lines in `src`. The patches are +49 -16 lines for the four fixes, +436 -72 for the baseline and +1,631 -128 for everything on top.

## What 0.5.6 changed in our issues

Every issue text's example was run with the released 0.5.5 and 0.5.6 binaries ([`older-issue-texts-0.5.5-0.5.6.txt`](older-issue-texts-0.5.5-0.5.6.txt): 129 the same, 1 changed), and the re-check script ran the issues and reproducers of this repository ([`RECHECK-0.5.5-to-0.5.6.md`](RECHECK-0.5.5-to-0.5.6.md)).

| What | Result on 0.5.6 |
|---|---|
| #1040 (`cannot deduce template arguments` in the third of three files) | fixed, with the one line of our issue (`td->is_ctor` in `template_hidden`). Still open on GitHub |
| the held example for #92 (a pointer to `field<int>` fixes the value of a static member too early) | fixed: exits with 0 as with GCC. 0.5.6 no longer makes the instance when only a pointer to it is declared |
| reproducer 18 (`std::is_scoped_enum` as a base class) | fixed |
| #1082, #1083, #1120, #1179, #1184, #885, #958, #116 (operator case), #168, #184, #188, #214 | unchanged: their examples still fail |
| #1089 (the loop in `read_reached`) | unchanged: `read-line-scan-0.5.5.patch` applied as it was |
| #865, #866, #868, #391, #393, #493 | unchanged: same times and memory |
| #890 (headers read again) | its example was not timed again; the read phase of the Widgets build is what it was (21 s) |
| #675 (rebuild with `--cache`) | **slower**: cold 2.2 s on 0.5.5, 5.6 s on 0.5.6; after an edit the rebuild still takes about as long as the cold build. The added time is #1661 |
| #864 (`operator co_await`), first example | 0.55 s on 0.5.5, 0.08 s on 0.5.6 (one run each; not looked into) |

The release notes list more that our builds do not meet: `static_assert` outside templates is now checked (#410), `rbegin()` returns `std::reverse_iterator` for every container (#32), fewer copies when containers grow.

## What the Widgets program needs on 0.5.6

Released 0.5.6 reports 402 errors in the one command (664 C++ files, 144 objects): 395 `call to '...' is ambiguous` and 7 `invalid operands`. `kit/patches/widgets-fixes-0.5.6.patch` (four parts, +49 -16 lines) makes it build and print its two lines.
Errors when one part is left out, one build each ([`raw/checks/five.txt`](raw/checks/five.txt)); the parts are in [`patches/`](patches/):

| Part | What it is | Errors without it |
|---|---|---|
| `issue-116.patch` (1 line) | with C objects in the command, only the first `static` overload of a name in each read of a header gets its own table entry (`pick`, `perp`, `blend_pixel`) | 328 |
| `issue-116c.patch` (8 lines) | the same for operators that are found through their argument types | 282 |
| `issue-119.patch` (+39 -16 lines) | an operator declared again in a second file is taken for a new function; the corrected version of [`../0.5.5/fix119/`](../0.5.5/fix119/README.md) | 15 |
| `enumerator-struct.patch` (1 line) | #1082: a header with an enumerator and a struct of the same name gives `redefinition` in a C file (`md4c.h`) | 1 |

The four counts are those of 0.5.5. The fifth part of 0.5.5, for #1040, is in the release.

## New in 0.5.6

Both come from one change of the release: the iterators of `std::vector` and `std::string` are class types and no longer pointers.

### #1660: a class type named through an alias of a `std::vector`

```cpp
#include <vector>
using C = std::vector<int>;
int main() {
    C v{1, 2, 3};
    C* p = &v;
    auto it = p ? p->cbegin() : C::const_iterator{};   // 0.5.6: cannot convert 'int' to 'std::vector<int>::const_iterator'
    return (it == v.cbegin()) + (C::iterator() == C::iterator{});
}
```

- 0.5.4, 0.5.5 and GCC build it and it exits with 2. [`regressions/class-through-vector-alias/`](regressions/class-through-vector-alias/) has it as `a.cpp`.
- `b.cpp` there is the older form: `C::value_type{}` for a vector of a class, and `C::const_reverse_iterator()`, fail on 0.5.4, 0.5.5 and 0.5.6. Until 0.5.5 the plain iterators were pointers, so they took the route for scalars and worked.
- **Where Qt meets it:** `qtestlog.cpp` of the test library, `LoggersContainer::const_iterator{}`. With the 0.5.6 patches as merged, the application's test programs stopped there with 22 errors ([`raw/checks/before-alias-fix/`](raw/checks/before-alias-fix/)); the Widgets program and the application itself built.
- **The change:** `fix.patch` there, 14 lines in `Parser::primary_full`: in the branch for other type names, a class is built the way a class named directly is. With it both examples and 18 variations give what GCC gives, and it is part of `baseline-0.5.6.patch`.

### #1661: comparing vector iterators is quadratic in the number of vector types

[`regressions/vector-iterator-compare-quadratic/`](regressions/vector-iterator-compare-quadratic/): one file with N element types, and for each a function with `v.begin() == v.end()`. `ftlc -w -fsyntax-only`, best of 3, one fast core, in seconds:

| Vector types | 0.5.5 | 0.5.6 |
|---|---|---|
| 2,000 | 0.00 | 0.13 |
| 4,000 | 0.01 | 0.46 |
| 8,000 | 0.02 | 1.81 |
| 16,000 | 0.04 | 11.59 |

- The same with `v.end() - v.begin()`, with a loop over `v.begin()` to `v.end()`, and through `std::sort` and `std::find` on vector iterators. `v.begin()` alone, `*v.begin()` and `++i` grow in proportion.
- **Cause:** `Parser::contig_iter_operator` (`src/front/sema_owning.cpp`, new) first asks whether the program declares an operator of that name, and walks the whole overload chain of the name to find out. Every vector iterator type adds library operators to the chain. A sampled profile has 61% of the time there; a counter in the loop gave 24, 96 and 384 million steps for 2,000, 4,000 and 8,000 types.
- **How we met it:** section 4 of the re-check script. The generator of #675 (400 files, 20 classes each that fill and sort a `std::vector` of themselves): analysis 0.84 s on 0.5.5 and 3.75 to 3.89 s on 0.5.6.
- **Qt does not show it**: the Qt builds have few vector types, and the tables below are the same for both releases.
- No change tried. Our operator-lookup switches (`FTLC_FAST_OPS`, `FTLC_FAST_OPMEMO`) do not cover it: 8,000 types take 4.7 s with the baseline and 3.3 s with everything on (a slower core, other jobs running).
- `std::list` iterators have an older form of the same growth, which 0.5.6 makes worse: 8,000 list types take 10.2 s on 0.5.5 and 57.0 s on 0.5.6 (single runs, a slower core, other jobs running).

## Measurements

One session on an otherwise idle machine, rows in turn, two rounds (`first / second`). Raw outputs: [`raw/`](raw/); `raw/session.txt` has the order.

**Widgets program** (CPUs 0-7, 6 back-end threads, 12 GB cap):

| | Errors | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB |
|---|---|---|---|---|---|---|
| 0.5.6 released | 402 | 78.8 / 79.4 | stops at the errors |  |  | 8.48 / 8.48 |
| 0.5.6 with the four fixes | 0 | 82.4 / 85.1 | 20.2 / 21.5 | 58.0 / 59.2 | 3.3 / 3.4 | 8.89 / 8.90 |
| 0.5.6 baseline | 0 | 82.9 / 82.8 | 21.3 / 21.2 | 57.4 / 57.2 | 3.4 / 3.4 | 6.53 / 6.54 |
| 0.5.6 baseline + the one-line loop fix | 0 | 55.2 / 55.3 | 21.4 / 21.3 | 29.5 / 29.7 | 3.5 / 3.5 | 6.53 / 6.54 |
| 0.5.6 everything, switches off | 0 | 55.5 / 54.7 | 21.5 / 20.5 | 29.7 / 29.8 | 3.4 / 3.6 | 6.51 / 6.51 |
| **0.5.6 everything on** | 0 | **13.5 / 13.2** | 1.3 / 1.1 | 8.4 / 8.4 | 3.0 / 3.1 | **3.74 / 3.74** |
| 0.5.5 released | 459 | 79.1 / 79.1 | stops at the errors |  |  | 8.32 / 8.32 |
| 0.5.5 baseline | 0 | 85.2 / 83.4 | 22.9 / 20.9 | 58.1 / 58.0 | 3.4 / 3.6 | 6.51 / 6.48 |
| 0.5.5 baseline + the one-line loop fix | 0 | 57.1 / 55.1 | 22.3 / 20.7 | 30.5 / 30.2 | 3.5 / 3.4 | 6.51 / 6.49 |
| 0.5.5 everything on | 0 | 13.5 / 13.3 | 1.2 / 1.1 | 8.5 / 8.5 | 3.1 / 3.1 | 3.80 / 3.78 |

**Whole application** (993 source files, 1,153 objects; 24 CPUs, 12 back-end threads, 19,500 MB cap):

| | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| 0.5.6 baseline | 215.3 / 221.3 | 40.8 / 39.1 | 161.0 / 165.1 | 9.9 / 12.8 | 15.22 / 15.18 | 2,768 / 2,768 |
| 0.5.6 baseline + the one-line loop fix | 115.0 / 117.0 | 42.2 / 41.5 | 59.6 / 60.5 | 10.0 / 11.1 | 15.21 / 15.21 | 931 / 931 |
| **0.5.6 everything on** | **38.7 / 40.3** | 8.5 / 10.4 | 21.4 / 21.7 | 5.7 / 5.8 | **9.71 / 9.73** | 403 / 403 |
| 0.5.5 baseline | 219.8 / 227.4 | 43.1 / 44.0 | 163.2 / 167.8 | 10.0 / 11.7 | 15.17 / 15.16 | 2,775 / 2,775 |
| 0.5.5 baseline + the one-line loop fix | 116.7 / 121.8 | 41.3 / 41.5 | 60.6 / 65.6 | 11.2 / 10.9 | 15.18 / 15.18 | 939 / 939 |
| 0.5.5 everything on | 39.2 / 40.1 | 8.7 / 9.0 | 21.9 / 22.0 | 5.8 / 5.8 | 9.73 / 9.75 | 404 / 404 |

- "Baseline + the one-line loop fix" is the kit's `scanfix`: the baseline with `read-line-scan-0.5.6.patch` (#1089). The Widgets program it writes is byte for byte the baseline's.
- "Everything, switches off" is the baseline plus the parts of the everything patch that have no switch; they include that line. Its Widgets program is byte for byte the baseline's too. It was not run on the application this time.
- The released compilers were not run on the application: they stop at errors.
- The 0.5.5 compilers were built again for this session from the tag's patches with the 0.5.5 release.
- The switches are those of [`kit/README.md`](../../kit/README.md). No switch was measured alone.

## The baseline for 0.5.6

`kit/patches/baseline-0.5.6.patch`, +436 -72 lines in 19 files, against the released source.

- **Carried over by a three-way merge** (clean 0.5.5, 0.5.5 with our patch, clean 0.5.6; [`scripts/merge3.sh`](scripts/merge3.sh)). Two conflicts, the same two in every tree ([`scripts/resolve.py`](scripts/resolve.py)):
  - `template_hidden` in `parser_impl.h`: 0.5.6 has our #1040 line. We took the release's line.
  - `sema_templates.cpp`: 0.5.6 added a condition (`decl_ptr_lazy_`) to the line where our part for `std::pair` adds one. Both are kept.
- **Dropped:** the part for #1040.
- **Added:** the 14 lines for #1660.
- **Kept, not tested one by one on 0.5.6:** everything else of the 0.5.5 baseline. The example of every issue behind a kept part still fails with released 0.5.6, except those that 0.5.5 already repaired while Qt still needed our part (#116, #119, #169).

## Checks

| Check | Baseline | Everything on |
|---|---|---|
| Widgets program | 0 errors, prints the two lines | the same |
| 19 QtCore tests against GCC | 19 of 19 the same | 19 of 19 the same |
| The application's 189 test programs | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| Application start without network | still running after 10 s; the picture of the first window is the same file as with the 0.5.5 baseline | the same |
| Issue texts, against released 0.5.6 | 10 changed, all from wrong to right: #1082, #1083, #1120, #1184, #1660, #885 and the older #168, #184, #188, #214 | against the baseline 3 more pass (texts 23, 55, 57) |
| Reproducers of what Qt needs | as released 0.5.6, except that the operator case of #116 now passes | one more passes (23) |
| 1,000 generated template programs | 0 wrong (released 0.5.6: 58 rejected, as 0.5.5) | 0 wrong |
| 1,000 generated `static` programs, 887 valid | 175 wrong or rejected, the same count as released 0.5.6 | 0 wrong |
| 5,000 generated overload programs with a C file in some commands, 4,933 valid | rejects 207 (released 0.5.6: 1,523); **1 is a program the release builds** | rejects 351, of which 119 are programs the release builds |
| 5,000 without a C file, 4,944 valid | rejects 132 (released: 1,545); none that the release builds | rejects 332, of which 160 are programs the release builds |

- The last two rows are the generator of [`../0.5.5/fix119/`](../0.5.5/fix119/README.md), run because of what we learned there. They show the two known faults of our patches, unchanged from 0.5.5: the corrected #119 part still loses about one valid program in several thousand when a C file is in the command, and the everything compiler with its switches on is weaker on this family (some programs end with "out of memory" under the 6 GB limit of the run).
- The checks were run twice: once with the patches as merged, which is how the test library's error was found, and again with the #1660 change. The table is the second run; the first is in [`raw/checks/before-alias-fix/`](raw/checks/before-alias-fix/).
- The application is only started in a sandbox without network (it reports to the project's real Sentry); nothing that needs an account was exercised.
- `kit/build_compilers.sh` with the 0.5.6 source and the patches published here builds `sixfix`, `baseline`, `scanfix` and `everything` compilers that are byte for byte the measured ones.

## Not done

- Released 0.5.6 and the four-fix compiler on the application.
- Each kept baseline part alone, and each switch alone, on 0.5.6.
- A change for #1661.
- A profile of the 0.5.6 baseline: its times and instruction counts match 0.5.5's, so the ranking of 0.5.5 was taken as still valid.
- ftlc's own tests: the release does not ship them. The patches are evidence and a starting point, not merge-ready code.

## Files

| Path | What |
|---|---|
| `RECHECK-0.5.5-to-0.5.6.md` | output of [`../recheck.py`](../recheck.py): issue examples, reproducers, which 0.5.5 patches still applied, the commands of #493 and #675, the released compiler on the Widgets program |
| `older-issue-texts-0.5.5-0.5.6.txt` | every issue text's example on both releases |
| `patches/` | the four parts of `widgets-fixes-0.5.6.patch`, one file each, and the change for #1660 |
| `regressions/` | small examples for #1660 and #1661 |
| `scripts/` | the merge, the builds, the checks and the session as run (paths are ours: `<qt>` is our project folder) |
| `raw/` | outputs of the measuring session (`session.txt`, `tables.md`, `widgets/`, `app/`) and of the checks (`checks/`) |
| [`../../kit/patches/`](../../kit/patches/) | `widgets-fixes-0.5.6.patch`, `baseline-0.5.6.patch`, `everything-on-baseline-0.5.6.patch`, `read-line-scan-0.5.6.patch` |
