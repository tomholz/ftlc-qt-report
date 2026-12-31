# The same builds with ftlc 0.5.4 and 0.5.5

Measured on 2026-12-29, the day both came out (0.5.4 at 03:24 UTC, 0.5.5 at 14:02 UTC), on the machine and with the commands of the [original report](../../history/0.4.28.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The earlier releases are in [`../0.5.0/`](../0.5.0/README.md).

## In short

- **0.5.4 changes nothing for this workload.** It repairs #392. The 0.5.3 patches apply unchanged, the released compiler stops at the same 403 errors, and the Widgets program costs what it cost on 0.5.3.
- **0.5.5 repairs the examples of twelve of our issues**, and rewrites much of the code that decides which declarations each file sees. All twelve were closed as fixed in 0.5.5.
- **Released 0.5.5 still cannot build the Widgets program: 459 errors** (0.5.4: 403). It needs five fixes (+50 -17 lines). Three are for older issues whose Qt cases 0.5.5 does not cover (#116 twice, #119), two are for bugs new in 0.5.5 (#1040, #1082). One of the five, our part for #119, turned out to reject valid programs; it was replaced the same day (see "Our part for #119: a fault, and the correction").
- **We found four bugs that are new in 0.5.5.** Three are filed with a small example and a tried change: #1040 and #1082 (they stop Qt) and #1083 (a valid call to a function template is rejected). The fourth is a loop that makes compile time grow with the square of the number of files; the author of the fork `pakompom/ftlc` filed it the same day as #1089, with the same change, before we did.
- **The 0.5.5 baseline is slower than the 0.5.3 one: Widgets 83 s instead of 55 s; the application 213 to 221 s instead of 147 s (0.5.0).** On Widgets that loop is the whole difference: with its one-line fix the baseline takes 53.5 / 55.4 s. On the application the same line alone gives 112 s (one run), which is less than the 0.5.0 baseline took.
- **With everything on, 0.5.5 builds the Widgets program in 13 s with a 3.8 GiB peak and the application in 36 to 38 s with a 9.8 GiB peak**, the same as 0.5.3 and 0.5.0 with our changes. All checks pass: 19 QtCore tests, the application's 189 test programs (3,424 checks), and the start without network.
- **The baseline patch is smaller** (+422 -72 lines, was +506 -111): 0.5.5 has its own fixes for twelve of its parts. One part we first dropped is still needed, and it is a wrong result without a message, now filed as #1120.

## 0.5.4

- 18 source files differ from 0.5.3, about 190 lines. The change that touches our issues: an explicit `-O` on a link of object files is honoured (#392, closed).
- The example of #392 is repaired. Every issue example that the re-check script runs, and every reproducer, behaves as on 0.5.3 ([`RECHECK-0.5.3-to-0.5.4.md`](RECHECK-0.5.3-to-0.5.4.md)).
- The kit then took the 0.5.4 source and used the 0.5.3 patches (since 2026-12-29 the kit takes 0.5.5 only; that state is the tag `with-older-releases`). Widgets program with the kit, two runs each, same session as the 0.5.5 runs under "Our re-run" below: released, 403 errors; `sixfix` 61.0 / 55.8 s and 8.85 / 8.83 GiB; baseline 59.1 / 53.5 s and 6.47 / 6.46 GiB; everything on 12.7 / 12.6 s and 3.79 / 3.78 GiB; all three print the two lines.
- **Not done on 0.5.4:** the whole application, the QtCore tests, the application's tests.

## What 0.5.5 changed in our issues

Each example was run with the released 0.5.4 and 0.5.5 binaries and compared with GCC 16.2.1; variations of each example were run too ([`issues-check.md`](issues-check.md)).
"Fixed" below means the examples in the issue. Qt needs more than the examples of #116 and #119: see the next section.

| Issue | On GitHub | Result on 0.5.5 |
|---|---|---|
| #89, #118, #119, #125, #138, #158, #183, #202, #212, #213 | closed, "Fixed in 0.5.5" | examples fixed |
| #216 | closed, "Fixed in 0.5.5" | main example fixed; the reference-parameter case of the issue still prints 0 where GCC prints 5 |
| #51 | closed later that day, "Fixed in 0.5.5" | fixed: both examples and all 32 names of its table |
| #409 | closed later that day, "Fixed in 0.5.5" | fixed: all three examples behave as with GCC |
| #116 | open | the function example is fixed; the operator example of our comment still fails (`call to 'operator~' is ambiguous`) |
| #203 | open | not fixed: peak memory is the same (80 members: 435 MB). 0.5.4 could not run the larger sizes because of #202 |
| #214, #168, #184, #188, #885 | open or closed as tracked in #90, #91, #92 | unchanged: their examples still fail |
| #865, #866, #868, #391, #393, #493, #675, #890, #958, #386 | open | unchanged: same times and outputs as on 0.5.3 |

- The limit of #202 is gone: its generator with 240 members compiles (it needs 3.7 GB).
- The held example for C++26 pack indexing now compiles and runs correctly.
- `interpolate_rgba32f`, the errors of #183 and #125 no longer appear in the Widgets build.
- All 106 issue texts, 0.5.3 against 0.5.5: [`older-issue-texts-0.5.3-0.5.5.txt`](older-issue-texts-0.5.3-0.5.5.txt). The reproducers of what Qt needs: [`RECHECK-0.5.3-to-0.5.5.md`](RECHECK-0.5.3-to-0.5.5.md).

## What the Widgets program needs on 0.5.5

Released 0.5.5 reports 459 errors in the one command (664 C++ files, 144 objects). `kit/patches/widgets-fixes-0.5.5.patch` (five parts, +50 -17 lines) makes it build and print its two lines.
Errors when one part is left out, one build each ([`raw/checks/five.txt`](raw/checks/five.txt)); the parts are in [`patches/`](patches/):

| Part | What it is | Errors without it |
|---|---|---|
| `issue-116.patch` (1 line) | With C objects in the command, only the first `static` overload of a name in each read of a header gets its own table entry. 0.5.5 repairs the example of #116, which calls the first overload; a call to the second one still fails, on 0.5.3 to 0.5.5 ([`regressions/static-second-overload`](regressions/static-second-overload/)). Qt's `pick`, `perp`, `blend_pixel` and others have that shape | 328 |
| `issue-116c.patch` (8 lines) | The same for operators that are found through their argument types: the example in our comment on #116 | 282 |
| `issue-119.patch` (+39 -16 lines) | An operator declared again in a second file is taken for a new function. 0.5.5 repairs the example of #119, but `operator==` in three of Qt's files still fails. Qt's case does not come from a `using` declaration: it comes from a file-local `template ... static bool operator==` in `qhighdpiscaling.cpp` ([`regressions/operator-after-local-template`](regressions/operator-after-local-template/), fails on 0.5.3 to 0.5.5). #1090, filed the same day by the author of the fork, is the same kind of failure. **The first version of this part (14 lines) had a fault; this is the corrected one: see below** | 15 |
| `issue-1040.patch` (1 line) | **New in 0.5.5, #1040:** deduction from a constructor fails when the header was read twice (`QMutexLocker locker(&mutex);`) | 144 |
| `enumerator-struct.patch` (1 line) | **New in 0.5.5, #1082:** a header with an enumerator and a struct of the same name gives `redefinition` in a C file (`md4c.h`). Hidden behind the other errors until they are fixed | 1 |

## Our part for #119: a fault, and the correction

**The first version of our change for #119 rejected valid programs that the released compilers accept.** It was in `widgets-fixes-0.5.5.patch`, in the baseline and in the everything patch, and it still is in the patches for the earlier releases (checked: 0.4.28, 0.5.0, 0.5.3).

- [`regressions/our-119-part-rejects`](regressions/our-119-part-rejects/), `ftlc f.cpp main.cpp`: released 0.4.28, 0.5.0, 0.5.4 and 0.5.5 and GCC build it and it exits 0. With the first version: `invalid operands 'S' and 'S' to binary 'operator=='`. It is the example of the table above without its `namespace n {}` line.
- None of our checks caught it: the Widgets program, the 19 QtCore tests, the application and its 189 test programs, and the generated programs all passed with it.
- **The three 0.5.5 patches now carry a corrected part** ([`fix119/`](fix119/README.md)). It drops the 14 lines, changes the end-of-file clean-up that #1090 describes, and widens the compiler's own search for an earlier declaration. It also repairs the example of #1090.
- **The corrected part is better, not complete.** A generator written for this family gives, over 21,240 valid programs with a C file in some commands: released 0.5.5 rejects 6,735; the first version's baseline rejects 4,893, of which 46 are programs the release builds; the corrected baseline rejects 907, of which 3 are programs the release builds. Without a C file in the command: the corrected baseline loses none of 9,885 (the first version lost 26).
- All checks of this page pass with the corrected compilers (re-run: [`fix119/`](fix119/README.md#checks-with-the-corrected-compilers)). The timing tables below were measured with the first version.
- The Widgets program can also do without the part: with `EnumLookup`'s `operator==` in `qhighdpiscaling.cpp` written as a member function, the compiler with the other four fixes builds the program with 0 errors, and released 0.5.5 reports 444 errors instead of 459, none of them for `operator==` (one build each).

## New in 0.5.5

| Issue | What happens | Tried change |
|---|---|---|
| #1040 | `L lc(&c);` fails with `cannot deduce template arguments for 'L'` in the third of three files | 1 line in `template_hidden` |
| #1082 | `redefinition of 'name'` with two C++ files and a C file | 1 line in `type_below_function` |
| #1083 | `no matching function for call to 'f(int)'` for a function template of a header the file includes, when headers have a directive before their include guard. 58 of 1,000 generated valid programs are rejected; 0.5.4 rejects none | +12 -1 lines: [`regressions/template-not-found-guard-reentry/fix.patch`](regressions/template-not-found-guard-reentry/fix.patch) |
| #1089 (filed by the fork's author) | Compile time grows with the square of the number of C++ files: 4,000 small files take 12.2 s instead of 0.4 s | 1 line: `kit/patches/read-line-scan-0.5.5.patch`, the same change as in #1089 |

The examples are in [`regressions/`](regressions/). #1083 is the fault we found earlier in our own first patch for #190 ([`../../blockers/`](../../blockers/README.md), section 3); 0.5.5 has the same check without the correction.

## Measurements

One session on an otherwise idle machine, rows in turn, two rounds (`first / second`). Raw outputs: [`raw/`](raw/); `raw/session.txt` has the order.

**Widgets program** (CPUs 0-7, 6 back-end threads, 12 GB cap):

| | Errors | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB |
|---|---|---|---|---|---|---|
| 0.5.5 released | 459 | 80.6 / 78.0 | stops at the errors | | | 8.33 / 8.30 |
| 0.5.5 with the five fixes | 0 | 85.8 / 86.0 | 21.1 / 21.1 | 60.4 / 60.7 | 3.4 / 3.4 | 8.88 / 8.89 |
| 0.5.5 baseline | 0 | 83.5 / 82.8 | 20.8 / 20.3 | 58.5 / 58.1 | 3.4 / 3.5 | 6.52 / 6.49 |
| 0.5.5 everything, switches off | 0 | 56.3 / 53.3 | 21.4 / 19.7 | 30.5 / 29.5 | 3.5 / 3.4 | 6.53 / 6.52 |
| **0.5.5 everything on** | 0 | **13.0 / 12.6** | 1.2 / 1.1 | 8.1 / 8.0 | 3.0 / 2.9 | **3.78 / 3.79** |
| 0.5.3 baseline | 0 | 56.7 / 53.7 | 21.4 / 19.5 | 31.0 / 30.2 | 3.4 / 3.3 | 6.46 / 6.44 |
| 0.5.3 everything on | 0 | 12.3 / 12.3 | 1.1 / 1.1 | 7.6 / 7.6 | 3.0 / 2.9 | 3.76 / 3.78 |

**Whole application** (993 source files, 1,153 objects; 24 CPUs, 12 back-end threads, 19,500 MB cap). The comparison rows are 0.5.0, run again in this session, because the application was not measured on 0.5.1 to 0.5.4:

| | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| 0.5.5 baseline | 212.9 / 221.2 | 37.4 / 43.4 | 162.0 / 164.0 | 10.0 / 10.2 | 15.17 / 15.17 | 2,775 / 2,775 |
| 0.5.5 everything, switches off | 111.8 / 111.7 | 39.0 / 39.1 | 59.2 / 59.1 | 10.1 / 9.9 | 14.91 / 14.91 | 930 / 930 |
| **0.5.5 everything on** | **35.5 / 37.7** | 6.9 / 7.4 | 20.3 / 21.4 | 5.4 / 5.9 | **9.75 / 9.76** | 404 / 404 |
| 0.5.0 baseline | 147.1 / 148.1 | 40.9 / 41.4 | 92.4 / 93.2 | 10.0 / 9.9 | 15.55 / 15.56 | 1,051 / 1,051 |
| 0.5.0 everything on | 37.0 / 36.6 | 7.2 / 7.2 | 20.8 / 20.7 | 5.9 / 5.7 | 9.70 / 9.69 | 407 / 407 |

- "Everything, switches off" is the baseline plus the parts of the everything patch that have no switch. They include the one-line loop fix below and our template changes. The Widgets program it writes is byte for byte the baseline's.
- Released 0.5.5 was not run on the application: it stops at errors.
- The switches are those of [`kit/README.md`](../../kit/README.md) without `FTLC_FAST_SIG`. `FTLC_FAST_COAWAIT`, `FTLC_AUTO_MEMO` and `FTLC_FAST_ACCESS` do nothing, as on 0.5.3. No switch was measured alone on 0.5.5.

## Where the 0.5.5 baseline loses its time

A sampled profile of the two baselines on the Widgets program shows analysis at 57.2 s on 0.5.5 against 27.4 s on 0.5.3, and reading at 14.6 against 14.0 s ([`raw/checks/prof-b55.txt`](raw/checks/prof-b55.txt), `prof-b53.txt`; other jobs were running).
One function, `Parser::view_hides`, takes 27.7 s and is not in the 0.5.3 profile. The time is in `Parser::read_reached` (`src/front/parser.cpp`, new in 0.5.5), which is inlined there:
once per source file it walks the tokens from the start of that file to the **end of the whole program** to find where each header was read.

`kit/patches/read-line-scan-0.5.5.patch` stops the walk at the end of the file. It applies to the released source and to the baseline, and is already part of the everything patch.

| | Widgets, wall s | Application, wall s |
|---|---|---|
| 0.5.5 baseline | 82.6 / 84.4 | 212.9 / 221.2 |
| 0.5.5 baseline + the one line | 53.5 / 55.4 | 112.4 (one run) |

- The Widgets rows and the application row with the line are from the re-run session below; the application baseline is from the measuring session, about an hour earlier.
- The Widgets programs with and without the line are byte for byte the same, and the peak is the same (6.5 GiB; application 15.2 GiB).
- The application with the line needs 939 × 10^9 instructions, against 2,775 without it and 1,051 for the 0.5.0 baseline. So in this one run the 0.5.5 baseline with the line is faster than the 0.5.0 baseline (147 s). "Everything, switches off" (112 s, 930 × 10^9) is nearly the same build: our template changes without a switch add little.
- Small example, [`regressions/read-reached-quadratic/`](regressions/read-reached-quadratic/): N files that each include one header, best of 3, in seconds:

  | Files | 0.5.4 | 0.5.5 | 0.5.5 with the line |
  |---|---|---|---|
  | 500 | 0.05 | 0.22 | 0.05 |
  | 1,000 | 0.10 | 0.84 | 0.11 |
  | 2,000 | 0.20 | 3.24 | 0.22 |
  | 4,000 | 0.41 | 12.15 | 0.45 |

## The baseline for 0.5.5

`kit/patches/baseline-0.5.5.patch`, +422 -72 lines in 19 files, against the released source. 0.5.5 rewrote the code most of our fixes touch, so the patch was merged by hand and each part was then tested for whether it is still needed.

- **Kept:** the five parts above; #168, #184, #188, #214, #885 (include cycles), #121 and #147; the correction for #1083; the memory parts (#139, #151, #152, #203, freeing trees and tokens); and the rest of #169 (below).
- **Dropped, because 0.5.5 has its own fix and every check passes without ours:** #122, #125, #138, #183, #185, #186, #190 (the main part), #202, #211, #212, #213, #216.
- **#169 is still needed.** Its example passes on 0.5.5, so we first dropped the part. The application then compiled, but 48 of its 189 test programs failed, most with a crash. The case that is left is an empty `[[no_unique_address]]` member of a second base, which glaze uses: #1120.
- Which of the kept parts the Widgets program or the application needs one by one was not tested, except the five.

## Checks

| Check | Baseline | Everything on |
|---|---|---|
| Widgets program | 0 errors, prints the two lines | the same |
| 19 QtCore tests against GCC | 19 of 19 the same | 19 of 19 the same |
| The application's 189 test programs | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| Application start without network | still running after 10 s; first window pixel for pixel that of the 0.5.0 baseline | the same |
| Issue texts, against released 0.5.5 | 6 changed, all from wrong to right: #1040, #168, #184, #188, #214, #885 | against the baseline 3 more pass (texts 23, 55, 57) |
| Reproducers of what Qt needs | as released 0.5.5, except that the operator case of #116 now passes | one more passes (23) |
| 1,000 generated template programs | 0 wrong (released 0.5.5: 58 rejected) | 0 wrong |
| 1,000 generated `static` programs, 887 valid | 175 wrong or rejected, the same count as released 0.5.3, 0.5.4 and 0.5.5 | 0 wrong |

With the switches off, the everything compiler writes a Widgets program that is byte for byte the baseline's.
The application is only started in a sandbox without network (it reports to the project's real Sentry); nothing that needs an account was exercised.

## Older bugs that came up

| Example in [`regressions/`](regressions/) | What happens | Releases | State |
|---|---|---|---|
| `empty-member-clears-byte` | wrong result without a message: one byte of a base is cleared in a global or `constexpr` object | 0.4.28 to 0.5.5 | filed as #1120, with a change of +7 -1 lines |
| `lookup-before-declaration` | a name declared further down in a header is already found when a second file reads the header with other macros: `no matching constructor` | 0.4.28 to 0.5.5 | not filed: the case of #168, which is closed as tracked in #90; our #168 part repairs it |
| `template-sees-other-files-function` | a template body sees an operator from a header that only another file includes: `call to 'operator+' is ambiguous` | 0.4.28 to 0.5.5 | not filed: the family of #90 and #1006 |

Also seen and not reported: the `static operator==` example of #120 (closed as tracked in #90) still fails on 0.5.5; `RENAME_NOREPLACE`, `RENAME_EXCHANGE` and `RENAME_WHITEOUT` are missing from `<stdio.h>`; a glaze test program stops at two `static_assert`s in `glaze/api/type_support.hpp` (not reduced).

## Our re-run

The port and the measurements above were made by one agent. The coordinating session then repeated the following from the published files:

- `kit/build_compilers.sh` with the 0.5.5 source built `baseline` and `everything` compilers that were byte for byte the measured ones. The patches have since changed (corrected #119 part): what it builds now is byte for byte what [`fix119/`](fix119/README.md) checked.
- Widgets program with the kit, two rounds, small jobs running beside them ([`verify/`](verify/)):

  | Compiler | Result | Wall, s | Peak, GiB |
  |---|---|---|---|
  | released 0.5.5 | 459 errors | 78.8 / 77.2 | 8.34 / 8.30 |
  | 0.5.5 `sixfix` (the five fixes) | prints the two lines | 90.0 / 84.6 | 8.89 / 8.90 |
  | 0.5.5 `baseline` | prints the two lines | 82.6 / 84.4 | 6.52 / 6.50 |
  | 0.5.5 `scanfix` (baseline + the one line) | prints the two lines | 53.5 / 55.4 | 6.51 / 6.50 |
  | 0.5.5 `everything`, switches off | prints the two lines | 59.3 / 55.6 | 6.53 / 6.52 |
  | 0.5.5 `everything`, switches on | prints the two lines | 12.6 / 12.6 | 3.81 / 3.79 |
  | released 0.5.4 | 403 errors | 47.5 / 49.5 | 8.38 / 8.38 |
  | 0.5.4 `sixfix` | prints the two lines | 61.0 / 55.8 | 8.85 / 8.83 |
  | 0.5.4 `baseline` | prints the two lines | 59.1 / 53.5 | 6.47 / 6.46 |
  | 0.5.4 `everything`, switches on | prints the two lines | 12.7 / 12.6 | 3.79 / 3.78 |

  The programs written by `baseline`, `scanfix` and `everything` with the switches off are byte for byte the same.

- Whole application, everything on, one run: 35.3 s, 9.76 GiB, 404 × 10^9 instructions. The program differs from the measured one in 5 bytes, all inside the build time that the application embeds.
- Whole application, baseline with only the one-line loop fix, one run: 112.4 s, 15.20 GiB (table above).
- The application's tests with the baseline: 189 of 189 test programs pass, 3,424 checks. With the baseline without the part for #1120: 141 of 189 pass; of the other 48, 37 crash and 11 fail.
- Each of #1082, #1083 and #1120 was checked with a compiler built from the released 0.5.5 source plus only its change, as was the loop fix.
- Not repeated: the two-round application session, the QtCore tests, the start of the application, the generated programs other than the 1,000 template programs (0.5.4: 0 rejected, 0.5.5: 58, 0.5.5 with the change of #1083: 0).

## Not done

- Released 0.5.5 and the five-fix compiler on the application.
- Each kept baseline part alone, and each switch alone, on 0.5.5.
- A version of our part for #119 that loses no program the release builds, and the correction for the patches of the earlier releases.
- ftlc's own tests: the release does not ship them. The patches are evidence and a starting point, not merge-ready code.
- 0.5.4: only the Widgets program.

## Files

| Path | What |
|---|---|
| `RECHECK-0.5.3-to-0.5.4.md`, `RECHECK-0.5.3-to-0.5.5.md` | output of [`../recheck.py`](../recheck.py): source differences, issue examples, reproducers, the released compiler on the Widgets program |
| `older-issue-texts-0.5.3-0.5.5.txt` | every issue text's example on both releases |
| `issues-check.md` | the fifteen issues that looked fixed, each checked with variations |
| `patches/` | the five parts of `widgets-fixes-0.5.5.patch`, one file each, and the first version of the #119 part |
| `fix119/` | the correction of the #119 part: what it does, a generator of programs for that family, results, the programs still lost |
| `regressions/` | small examples: the four new bugs, the three older ones, the Qt cases of #116 and #119, and the program our #119 part rejects |
| `raw/` | outputs of the measuring session and of the checks |
| `verify/` | outputs of the re-run |
| [`../../kit/patches/`](../../kit/patches/) | `widgets-fixes-0.5.5.patch`, `baseline-0.5.5.patch`, `everything-on-baseline-0.5.5.patch`, `read-line-scan-0.5.5.patch` |
