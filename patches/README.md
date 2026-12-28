# Speed changes for ftlc 0.4.28, as separate patches

> **Read with [`../final/`](../final/README.md)**, the authority for whole-application numbers and for the baseline.
> - *Affected:* the baseline here still contains `scratch_release` (in `src/front/sema_exprs.cpp`), a slow clean-up that our own fix for #203 added. Released ftlc does not contain it. Patch 07 repairs it. `final/` counts that repair as part of its baseline: 328 instead of 362 x 10^9 instructions for the Widgets program (times there: 31.7 to 32.2 s).
> - *Superseded:* the whole-application line (121.5 s, 47.8 s, 38.6 s). See the ladder in `final/`.
> - **Patch 01 has a regression** in its #190 part: it rejects some valid programs that released ftlc accepts. Apply [`../blockers/patches/issue-190-correction.patch`](../blockers/patches/) after it, or use [`../final/patches/baseline-0.4.28.patch`](../final/patches/), which includes the correction.

## Result
All of this is for the Widgets program (defined below), two runs each on a quiet machine, `-O3` (measured).

| Compiler | wall, s | peak, GiB | 10^9 instructions |
|---|---|---|---|
| baseline (0.4.28 + correctness fixes) | 32.6 / 31.7 | 6.18 / 6.18 | 362 / 362 |
| + patches 04 to 13, none of which changed an error message in our tests | 14.2 / 14.0 | 5.46 / 5.44 | 177 / 177 |
| + 14, delayed function bodies: errors in unused functions go unreported | 11.7 / 11.7 | 4.77 / 4.75 | 158 / 158 |

- **Most useful:** 04 header-memo. Alone it takes the time from 32.2 / 32.2 to 21.9 / 22.0 s, and it also fixes four wrong-result bugs (#386, #388, #389, #390).
- **Good value for few lines:** 05 operator-index (time), 08 friend-access (5 lines), 09 virtual-dispatcher-cases (memory, 0.5 GiB), 10 wide-dispatcher-once (4 lines).
- **Little or nothing on this program:** 12 signature-hash and 13 lazy-link-key. 11 hidden-friends adds nothing once 05 is in.
- **Not a gain over released ftlc:** 07 scratch-release only removes a cost that our own fix for #203 adds.
- **Risky:** 14 delayed-bodies. It had seven mistakes while we wrote it, one of them a silent wrong result, and it hides errors. See its section.
- Nine of the patches also work on the released source without our fixes; each makes some program cheaper there. The tenth, delayed bodies, needed four places adapted.

`series/` has 17 patches. Applied in order to the clean 0.4.28 source they give, byte for byte, the source of the compiler that the other chapters call "levers" (our speed changes on top of the correctness fixes) (`raw/series-check.txt`; measured).
Each patch starts with a text: its switch, what it changes, why that is faster, what could go wrong, what it does not handle. This file has the measurements and the evidence.

Words used here:
- **baseline**: 0.4.28 plus `01-correctness-fixes`; other chapters call it "fixed". It is not the baseline of `final/` (see the note above). The released compiler stops on the Qt program with 283 errors, so it cannot be the baseline for Qt.
- **combined compiler**: the source after patch 17. All switches are environment variables, off unless set.
- **Widgets program**: a label and a button with Qt 6.12.1 Widgets, 664 C++ files and 144 precompiled inputs in one command, `-O3`.

## The patches, in the order we recommend
| Patch | Switch | Lines | Files under `src/front/` | On the released source? |
|---|---|---|---|---|
| 01 correctness-fixes | always on | +500 -111 | 17 files, and `driver/main.cpp`, `support/common.h` | is the base |
| 02 array-parameter-const | always on | +2 -1 | `parse_decls.cpp:array_suffix_slow` | #409, already filed |
| 03 switch-helper | | +4 | `support/common.h:fast_on` | yes |
| 04 header-memo | `FTLC_HDRMEMO=1` | +347 -15 | `preprocess.cpp` (`exact_include`, `replay`, `exact_open`, `exact_close`, `ask_value`, `trace_change`), `include_expand.cpp:late_guard_in`, `lexer.h` | yes |
| 05 operator-index | `FTLC_FAST_OPS=1` | +178 -13 | `sema_overload.cpp` (`op_row`, `op_filter`, `op_never`, `op_candidates`, `op_deleted`, `adl_cands`, `user_operator_found`), calls of `chain_cut` in `parser.cpp`, `sema_classes.cpp` | yes |
| 06 operator-result-memo | `FTLC_FAST_OPMEMO=1` | +106 -10 | `sema_overload.cpp` (`op_memo_key`, `operand_bits`, `user_operator_found`), `parser_state.cpp:note_overload_decl`, `sema_templates.cpp` | yes |
| 07 scratch-release | `FTLC_FAST_SCRATCH=1` | +12 -4 | `sema_exprs.cpp:scratch_release` | **no: it speeds up our own patch 01** |
| 08 friend-access | `FTLC_FAST_ACCESS=1` | +4 -1 | `sema_classes.cpp:access_classes` | yes |
| 09 virtual-dispatcher-cases | `FTLC_X_ARMS=1` | +22 -1 | `sema_classes.cpp:build_dispatcher` | yes |
| 10 wide-dispatcher-once | `FTLC_LATE_WIDE=1` | +3 -1 | `sema_funcptr.cpp:build_fn_dispatchers` | yes |
| 11 hidden-friends | `FTLC_LAZYALL=2` | +25 -6 | `sema_overload.cpp` (`adl_cands`, `user_operator_found`) | yes |
| 12 signature-hash | `FTLC_FAST_SIG=1` | +35 -1 | `sema_overload.cpp` (`sig_hash`, `declare_func_impl`), `ast.h:Func` | yes |
| 13 lazy-link-key | `FTLC_FAST_LINK=1` | +5 -2 | `parser.cpp:link_earlier_unit_instance` | yes |
| 14 delayed-bodies | `FTLC_LAZYALL=1` | +585 -60 | `parser.cpp`, `parser_impl.h`, `parse_decls.cpp:delay_body`, `sema_templates.cpp:drain_lazy`, small changes in 4 more | yes, with 4 places adapted |
| 15 level-switch | `FTLC_X_LEVEL=0` | +1 | `driver/main.cpp` | for measuring only |
| 16 measuring, 17 not-proposed | several | +267 -30, +607 -55 | | not proposed |

Patches 05 and 06 both use `chain_cut`; 11 and 14 share the switch variable. Otherwise they are independent. `standalone/` has each idea as one patch against the released source
(04 to 06, 08 to 14); every one of them was applied to a clean copy without fuzz and built (measured).

## Each patch alone on the Widgets program
For each row we built a compiler from the baseline, the helper and that one patch, and set only its switch. In each round every row was built once, one after the other.
The tables show rounds 3 and 4, made when the machine was quiet (load average before each build 1.2 to 3.5; one build of ours at a time). In these rounds the baseline was built six times: 31.7 to 32.6 s.
So a difference in time below about 0.8 s means nothing. Rounds 1 and 2 ran while other large builds used the machine and took up to twice as long; their instruction counts and programs agree with rounds 3 and 4. All rounds: `python3 tools/table.py alone all`.
Machine: Intel Core Ultra 7 270K Plus, 24 cores, 30 GB of usable memory, Linux 7.3. Every build: pinned to CPUs 0-7, 6 back-end jobs (`FTLC_JOBS=6`), memory cap 8 GB, no ftlc cache, `--time` on. No run reached the cap.

| | wall, s | read + preprocess, s | parse + analysis, s | peak, GiB | 10^9 instructions | instructions vs baseline | sha256 of the program |
|---|---|---|---|---|---|---|---|
| baseline (01 only) | 32.2 / 32.2 | 5.2 / 5.2 | 23.0 / 23.1 | 6.19 / 6.19 | 362 / 362 | +0.0% | fecb40b3 |
| 04 header-memo | 21.9 / 22.0 | 1.2 / 1.2 | 17.1 / 17.2 | 5.96 / 5.96 | 274 / 274 | -24.5% | 8921d054 |
| 05 operator-index | 26.7 / 26.7 | 5.2 / 5.2 | 17.5 / 17.5 | 6.20 / 6.20 | 322 / 322 | -11.1% | fecb40b3 |
| 06 operator-result-memo | 29.1 / 28.9 | 5.2 / 5.2 | 19.9 / 19.8 | 6.17 / 6.17 | 322 / 322 | -11.1% | fecb40b3 |
| 07 scratch-release | 30.5 / 30.7 | 5.2 / 5.2 | 21.3 / 21.4 | 6.20 / 6.19 | 328 / 328 | -9.4% | fecb40b3 |
| 08 friend-access | 31.6 / 31.9 | 5.5 / 5.2 | 22.2 / 22.7 | 6.19 / 6.19 | 352 / 352 | -2.8% | fecb40b3 |
| 09 virtual-dispatcher-cases | 31.1 / 31.6 | 5.2 / 5.2 | 22.0 / 22.5 | 5.68 / 5.68 | 362 / 362 | -0.2% | fecb40b3 |
| 10 wide-dispatcher-once | 30.9 / 31.5 | 5.2 / 5.2 | 21.8 / 22.3 | 6.18 / 6.19 | 356 / 356 | -1.7% | fecb40b3 |
| 11 hidden-friends | 30.3 / 30.4 | 5.2 / 5.3 | 21.2 / 21.1 | 6.18 / 6.20 | 345 / 345 | -4.7% | fecb40b3 |
| 12 signature-hash | 32.1 / 31.9 | 5.2 / 5.2 | 22.9 / 22.7 | 6.21 / 6.21 | 360 / 360 | -0.6% | fecb40b3 |
| 13 lazy-link-key | 31.0 / 31.6 | 5.2 / 5.2 | 22.0 / 22.4 | 6.19 / 6.19 | 362 / 362 | -0.0% | fecb40b3 |
| 14 delayed-bodies | 27.5 / 28.4 | 5.2 / 5.2 | 18.6 / 19.3 | 5.03 / 5.04 | 319 / 319 | -11.9% | 66d4248d |
| 15 level-switch (level 0) | 29.0 / 28.8 | 5.2 / 5.2 | 22.8 / 22.6 | 6.19 / 6.20 | 289 / 289 | -20.3% | cbbbbfaa |
| 14 with 11 (FTLC_LAZYALL=3) | 23.5 / 23.2 | 5.2 / 5.2 | 14.6 / 14.4 | 5.03 / 5.04 | 265 / 265 | -26.9% | 66d4248d |
| the same + optional token check | 23.5 / 23.1 | 5.2 / 5.2 | 14.6 / 14.3 | 5.05 / 5.04 | 265 / 265 | -26.8% | 66d4248d |

How to read it: instructions are user-mode instructions of the whole process; on the baseline they differ by less than 0.1% between runs, so they carry the comparison.
Rows 12 and 13 do nothing measurable for this program: we recommend them last, or not at all unless you like them for other reasons.
Row 07 repairs a cost that our own fix in 01 adds. The baseline is therefore slower than a compiler with a better fix for #203 would be; do not count row 07 as a gain over released ftlc.
Rows 05, 06 and 11 overlap: they remove the same work in different ways.

## Added one after the other
Each row is the compiler after that patch of the series, with the switches of all rows up to it.

| | wall, s | read + preprocess, s | parse + analysis, s | peak, GiB | 10^9 instructions | instructions vs baseline | sha256 of the program |
|---|---|---|---|---|---|---|---|
| baseline, before | 32.6 / 31.7 | 5.3 / 5.2 | 23.3 / 22.7 | 6.18 / 6.18 | 362 / 362 | -0.0% | fecb40b3 |
| baseline, after | 32.2 / 32.2 | 5.2 / 5.2 | 23.0 / 23.0 | 6.20 / 6.20 | 362 / 362 | +0.0% | fecb40b3 |
| + 04 header-memo | 22.2 / 21.8 | 1.2 / 1.2 | 17.4 / 17.1 | 5.96 / 5.95 | 274 / 274 | -24.5% | 8921d054 |
| + 05 operator-index | 18.1 / 17.5 | 1.2 / 1.2 | 13.3 / 12.7 | 5.96 / 5.97 | 239 / 239 | -34.0% | 8921d054 |
| + 06 operator-result-memo | 17.1 / 17.0 | 1.2 / 1.2 | 12.4 / 12.1 | 5.92 / 5.94 | 228 / 228 | -37.0% | 8921d054 |
| + 07 scratch-release | 15.8 / 15.9 | 1.2 / 1.2 | 11.0 / 11.1 | 5.94 / 5.93 | 194 / 194 | -46.4% | 8921d054 |
| + 08 friend-access | 15.6 / 15.6 | 1.2 / 1.2 | 10.8 / 10.8 | 5.95 / 5.95 | 184 / 184 | -49.2% | 8921d054 |
| + 09 virtual-dispatcher-cases | 15.3 / 15.2 | 1.2 / 1.2 | 10.5 / 10.3 | 5.44 / 5.43 | 183 / 183 | -49.4% | 8921d054 |
| + 10 wide-dispatcher-once | 14.5 / 14.6 | 1.2 / 1.2 | 9.8 / 9.7 | 5.42 / 5.45 | 179 / 179 | -50.6% | 8921d054 |
| + 11 hidden-friends | 14.6 / 14.6 | 1.2 / 1.2 | 9.8 / 9.8 | 5.44 / 5.44 | 179 / 179 | -50.7% | 8921d054 |
| + 12 signature-hash | 14.3 / 14.4 | 1.2 / 1.2 | 9.6 / 9.6 | 5.44 / 5.46 | 177 / 177 | -51.1% | 8921d054 |
| + 13 lazy-link-key | 14.2 / 14.0 | 1.2 / 1.2 | 9.4 / 9.3 | 5.46 / 5.44 | 177 / 177 | -51.2% | 8921d054 |
| + 14 delayed-bodies | 11.7 / 11.7 | 1.2 / 1.2 | 7.1 / 7.1 | 4.77 / 4.75 | 158 / 158 | -56.5% | b83b8dd8 |
| + 15 level-switch (level 0) | 9.4 / 9.2 | 1.2 / 1.2 | 7.2 / 7.1 | 4.76 / 4.77 | 88 / 88 | -75.9% | b8816ea3 |
| combined compiler, same switches as row 14 | 11.6 / 11.8 | 1.2 / 1.2 | 7.1 / 7.2 | 4.75 / 4.76 | 158 / 158 | -56.4% | b83b8dd8 |

04 to 13 together: 32.2 to 14.1 s on average, parsing and analysis 23.0 to 9.4 s, peak 6.18 to 5.45 GiB.
The last step to level 0 is not a speed-up of the compiler: it makes less optimised code.

Whole application (993 files compiled directly, combined compiler, one run each, 6 jobs; not measured by patch): all switches off 121.5 s and 18.4 GiB; all switches of row 14 on 47.8 s and 16.0 GiB;
the same with the back end at level 0 38.6 s and 16.1 GiB (measured on 2026-12-27, extracted lines in `raw/whole-app/`).

## Is it the same as the combined compiler with one switch?
- A compiler built with no tags from our splitting tool is byte-identical to the baseline compiler, and one with all tags to the combined compiler (measured, `tools/mkcc.sh`).
- With all switches off, every compiler of the series makes a byte-identical program for a QtCore test, and needs between 0.3% fewer and 0.1% more instructions than the baseline (measured, `raw/offcost.txt`).
- On the Widgets program there is one exception: patch 07 already saves 3.6% of the instructions with its switch off (349 instead of 362 x 10^9; same program). Its switch does not cover the whole change. So the combined compiler with all switches off is 3.6% cheaper than the baseline, and rows from 07 on in the second table include this.
- The last two rows of the table above are the same switches in a prefix of the series and in the combined compiler: same program, same instruction count within noise.

## Safety evidence
All of this is measured. The release has no test suite (only `src`, `docs`, `plugins`), so we could not run ftlc's own tests: **our evidence stops at what is listed here.**

| Patch | 19 QtCore tests print the same as with GCC | those 19 programs, bytes vs switch off | Widgets program prints the same | ftlc built from its own source, one file | same, two files | 102 small programs, bytes vs switch off |
|---|---|---|---|---|---|---|
| 04 header-memo | 19 | 0 of 19 identical | yes | identical | identical | 102 |
| 05 operator-index | 19 | 19 | yes | identical | identical | 102 |
| 06 operator-result-memo | 19 | 19 | yes | identical | identical | 102 |
| 07 scratch-release | 19 | 19 | yes | identical | identical | 102 |
| 08 friend-access | 19 | 19 | yes | identical | identical | 102 |
| 09 virtual-dispatcher-cases | 19 | 19 | yes | identical | identical | 102 |
| 10 wide-dispatcher-once | 19 | 19 | yes | identical | identical | 102 |
| 11 hidden-friends | 19 | 19 | yes | identical | identical | 102 |
| 12 signature-hash | 19 | 19 | yes | identical | identical | 102 |
| 13 lazy-link-key | 19 | 19 | yes | identical | identical | 102 |
| 14 delayed-bodies | 19 | 0 | yes | identical (one file: the switch does nothing) | **differs** | 94; the other 8 print the same |
| 15 level 0 | 19 | 0 | yes | identical (one file: no effect) | differs, as it should | 51; the others print the same, apart from an address and a program's own size |
| 04 to 13 together | 19 | 0 (because of 04) | yes | identical | identical | 102 |
| 04 to 14 together | 19 | 0 | yes | identical | differs | 94; the other 8 print the same |

- Files: `raw/core/`, `raw/widgets-output.txt`, `raw/self-build.txt`, `raw/train-switches.txt`, `raw/train-nolazy.txt`. These checks used the combined compiler with one switch each.
- "ftlc from its own source" is `src/unity.cpp` of the clean release, `-O3`. Because the header memo and delayed bodies act only when several files are compiled together, it was also built with a small second file that includes some of the same headers.
- The two-file ftlc that delayed bodies made is a different binary. We used it, and the one made with all switches, to compile the 102 small programs: all 102 are byte-identical to what the normally built compiler makes (`raw/train-stages.txt`).
  Those two are clean 0.4.28, which cannot compile QtCore. So we did the same with the baseline source: built as two files with switches off, with delayed bodies, and with all switches.
  All three resulting compilers pass 19 of 19 QtCore tests, and their 19 programs are byte-identical to the baseline's (`tools/self2.sh`, `raw/self2.txt`).
- The small programs are the 51 files of `src/tools/train`, each compiled alone and with a second file.
- Why 04 changes the bytes: for one QtCore test the two programs have the same list of about 8,200 functions except for three small differences (a function present in one and missing in the other), and some functions differ in size. We did not trace the cause further.
- Messages: 72 programs with an error in a used function give the same text with every switch, alone and all together (`raw/errors.txt`).
- Self checks of 05, 06 and 12 on the Widgets program (`FTLC_FAST_CHECK=1`, patch 16): all 145,636 remembered operator results were computed again and agreed, and neither the index nor the signature hash reported a mistake. The same with delayed bodies: 125,823 of 125,823 (`raw/widgets/x-check*.txt`).
- 07 with freed nodes overwritten (`FTLC_POISON=1`): same Widgets program.
- The standalone patches on the released source: 102 of 102 small programs byte-identical, except delayed bodies: 94, and the other 8 print the same (`raw/train-standalone.txt`).

Patch 04 fixes four wrong-result bugs of 0.4.28. Checked on the examples of the issues, with two files each:

| Issue | g++ | released 0.4.28 | with 04 |
|---|---|---|---|
| #386 `#if` block before the include guard | `debug` | `lost` | `debug` |
| #388 `#ifndef X / #define X` default (two examples) | 100, 100 | 6, 6 | 100, 100 |
| #389 nested header already included | 0 | 1 | 0 |
| #390 headers that include each other | 2 | 0 | 2 |

## On the released source, without our fixes
Program: made by the script named in the table (`gens/`), `-std=c++20 -w`. Each number is from the released source built without and with the standalone patch, switch on. Two runs, in seconds (`tools/stock.sh`, `raw/stock.txt`, `raw/stock2.txt`). All programs are byte-identical before and after.
With the switch off, the patched compilers need the same instructions as the released source to within 0.5%, except 12 (3.5% more on its own example).
Most of these programs were made to show one cost; the factors say nothing about ordinary programs. Where the times are under 0.5 s, or the two columns are close (13), trust the instructions, not the times.

| Patch | program | released, s | patched, s | 10^9 instructions | peak, MB |
|---|---|---|---|---|---|
| 05 | `ops.py 1600 5000`: 1600 flag types with 8000 deleted operators | 1.31 / 1.29 | 0.20 / 0.19 | 14.71 -> 3.66 | 81 / 69 -> 79 / 79 |
| 06 | the same | 1.19 / 1.11 | 0.11 / 0.08 | 14.72 -> 0.22 | 81 / 77 -> 66 / 65 |
| 05 | the same, operators not deleted | 2.18 / 2.09 | 1.09 / 1.00 | 15.10 -> 9.17 | 65 / 67 -> 70 / 83 |
| 06 | the same, operators not deleted | 1.93 / 1.81 | 0.64 / 0.75 | 15.10 -> 4.49 | 81 / 76 -> 79 / 83 |
| 12 | `sig.py 12000`: overloads of a name that also names a template | 1.35 / 1.37 | 0.38 / 0.42 | 10.28 -> 0.99 | 64 / 64 -> 63 / 64 |
| 08 | `friends.py 3000`: 3000 classes befriend one operator | 2.82 / 2.70 | 0.24 / 0.21 | 91.84 -> 1.73 | 94 / 95 -> 95 / 93 |
| 13 | `insts.py 20000`: instances in two files | 1.20 / 1.21 | 1.07 / 1.18 | 1.93 -> 0.93 | 163 / 164 -> 171 / 150 |
| 10 | `casts.py 300 60`: 18,000 cast function pointers in 300 files | 2.84 / 2.95 | 0.50 / 0.48 | 16.45 -> 6.51 | 2493 / 2516 -> 1567 / 1568 |
| 09 | `arms.py 400 400`: 400 classes with 20 virtual functions, one per file | 0.17 / 0.17 | 0.10 / 0.12 | 2.35 -> 1.32 | 948 / 950 -> 112 / 114 |
| 04 | `headers.py 300 600`: shared headers | 0.25 / 0.13 | 0.10 / 0.10 | 2.60 -> 1.64 | 121 / 120 -> 121 / 120 |
| 04 | `deps.py 4000 600`: macro dependencies (#393) | 0.09 / 0.11 | 0.02 / 0.02 | 1.25 -> 0.06 | 187 / 187 -> 51 / 51 |
| 11 | `swap.py 3000 6000`: friend `swap` | 0.18 / 0.18 | 0.26 / 0.20 | 1.96 -> 1.96 | 89 / 89 -> 78 / 88 |
| 14 | `unused.py 2000 out`: unused members defined outside their classes | 3.60 / 4.44 | 2.90 / 1.65 | 13.76 -> 9.70 | 1193 / 1194 -> 793 / 795 |
| 11 | `stream.py 3000 6000`: friend `operator<<` of 3000 classes | 0.45 / 0.31 | 0.34 / 0.40 | 2.94 -> 2.37 | 73 / 73 -> 74 / 77 |
| 05 | `stream.py 3000 6000`: friend `operator<<` of 3000 classes | 0.24 / 0.37 | 0.14 / 0.16 | 2.94 -> 1.24 | 85 / 73 -> 75 / 75 |
| 06 | `stream.py 3000 6000`: friend `operator<<` of 3000 classes | 0.34 / 0.34 | 0.16 / 0.21 | 2.94 -> 1.64 | 73 / 73 -> 74 / 72 |

- 07 has no row: the code it speeds up is ours.
- 08 is a case where released ftlc is slower than g++: g++ 16.2.1 checks the same file (`-fsyntax-only`) in 0.5 to 0.8 s.
- 11: for named functions we found no program where it helps (`gens/swap.py`, no change). For operators 05 gains more on the same program.
- 14 on the released source needs four places adapted (`standalone/14-delayed-bodies.patch`), because patch 01 changed the same lines. It passed the small programs; it has not been used for anything large.

## Delayed function bodies (14): what you gain and what you give up
**Gain, Widgets program:** alone 32.2 / 32.2 to 27.5 / 28.4 s and 6.19 / 6.19 to 5.03 / 5.04 GiB; with 11, 23.5 / 23.2 s. On top of all other patches 14.2 / 14.0 to 11.7 / 11.7 s and 5.46 / 5.44 to 4.77 / 4.75 GiB.
14 and 11 save more together (97 x 10^9 instructions) than the sum of each alone (43 and 17); the same in the combined compiler (`raw/widgets/p-*.1.txt`). We did not find out why; with 05 in place the effect does not matter, because 05 already does the work of 11 for operators.

Where it comes from (measured with patch 16, `FTLC_REACH=1`, combined compiler, other switches off; seconds of analysis, machine busy, so read the proportions; `raw/widgets/x-reach.1.txt`):

| Body of a | used by the program | not used |
|---|---|---|
| template instance | 5.31 | 7.12 |
| function of ftlc's own library | 0.51 | 2.52 |
| member defined inside its class | 0.66 | 0.95 |
| member defined outside its class | 4.71 | 0.80 |
| inline, static or other free function | 1.89 | 1.02 |
| total | 13.09 | 12.41 |

The bodies that this patch newly delays are the last two rows: only 1.8 s of the 12.4 s. The other 10.6 s are template instances, library functions and in-class members, which ftlc analyses only when something mentions them. Much of that something is unused bodies, since most of this time goes away with the patch.
With 11 and 14 on, unused bodies still cost 2.3 s in this kind of measurement, nearly all in template instances (1.80 s) and ftlc's own library (0.40 s) (`raw/widgets/y-reach-lazy.1.txt`).

**What you give up:** an error in a function that nothing uses is not reported. #421 objects to exactly this for templates. We put 12 kinds of errors into 6 kinds of functions that nothing calls (`tools/diagnostics.py`, all cells in `raw/diagnostics.md`):

| Error in an unused | g++ reports | ftlc 0.4.28 with our fixes | with delayed bodies |
|---|---|---|---|
| free function, static function, inline function, member defined outside its class | 12 of 12 each | 12 of 12 each | **0 of 12 each** |
| member defined inside its class | 12 of 12 | 0 of 12 | 0 of 12 |
| function template | 6 of 12 | 1 of 12 | 1 of 12 |

So ftlc already accepts such errors in members defined inside their class; the patch extends that to all functions. For one's own code this is a real loss: a function that is written but not yet called is not checked at all, not even its syntax.
It also delays warnings in those bodies (follows from the design; not checked).

**Would a variant that parses but does not analyse keep the useful errors?** Not in ftlc as it is: `Parser` parses, looks up names and builds typed trees in one pass, and C++ cannot be parsed without knowing which names are types and templates.
A parse-only mode would be a second parser. We did not build one, and we do not know what it would cost. By their nature, 2 of the 12 kinds (unbalanced bracket, missing semicolon) are syntax errors that such a mode would find; the other 10 need lookup or types.

What we built instead is a check on tokens (`optional/delayed-bodies-token-check.patch`, 36 lines, `FTLC_LAZYCHECK=1`). ftlc has one already for templates that are never instantiated, `warnings.cpp:check_template_names`: a name used as a value that occurs only once in the whole program is an error.
The patch applies it to delayed bodies too and also reports brackets that do not pair. It restores 2 of the 12 kinds, "undeclared name" and "unbalanced (", in all four kinds of functions (8 of 48 cells; `raw/diagnostics-check.md`). On the Widgets program it reports nothing, so no false alarm there, and costs nothing measurable: 23.5 / 23.2 s without, 23.5 / 23.1 s with; same program. The 19 QtCore tests also pass with it, without a false alarm (`raw/core/o-CHECK.txt`). Not checked: larger programs.
It does not find a wrong type, a missing member, a missing semicolon or a misspelt type name.

**Our view:** adopt it only as an option that is off by default. Two ways to lose less, neither built nor measured: delay bodies only in files under directories that the user names (a library that is known to compile), and keep one's own code fully checked;
or analyse the remaining bodies after the program has been written, so that errors come late but do come.

**Limits of the prototype:** it acts only when several files are compiled in one command. It is the largest patch and the one most likely to hide a mistake.
During development we found and fixed seven mistakes in which a delayed body was analysed with the names or state of the wrong place (from our development logs):
overloads declared after the body were candidates; a header's static variable was taken from another file; a body of the last file used another file's names; members of class templates were hidden; a local class in a coroutine used the wrong file;
functions from a `.moc` file included in a `.cpp` were analysed in a later file; and so were constructors that ftlc tried to run at compile time for static objects.
**The first of these compiled and gave a wrong result (1109 instead of 1011), without any message**, and neither Widgets nor the 19 QtCore tests showed it. Several of the others appeared only when we tried a new, larger program. So more may remain, and passing our tests is weak evidence for this patch.
Side effect: static objects of the last kind are now initialised at program start instead of at compile time.
The small programs that show the mistakes are in `small/lazy/`: 23 combinations of files and orders, each with delayed bodies alone, with all switches, and with the standalone patch on the released source. All print the same lines as with g++ (`tools/traps.sh`, `raw/traps.txt`);
in 3 of the 23 two start-up lines come in another order than with g++, also with all switches off.


## What we ruled out or could not do
- A memo for single conversions (`FTLC_FAST_CONV`, in 17) did not help and is not proposed.
- Speed of single patches on the whole application: not measured.
- ftlc's own tests: not available to us. Other targets than x64-linux: not built.
- 06: whether a class that is completed later can change a remembered result was not proven, only not observed.

## What we would do next
Adopt 04 first: largest gain, and it closes four wrong-result bugs. Then 05 and 08 (local and simple to check), 09 and 10. Take 06 only with a self check like the one in 16 in your test runs.

## Reproduce
`tools/mkcc.sh <name> <tags>` builds a compiler with any subset of the ideas (tags in `tools/tags.py`); `tools/mkseries.sh` and `tools/mkstandalone.sh` write and check the patches; `tools/bench.sh <round> tools/list-alone.txt` (or `list-cum-run.txt`) makes the Widgets runs, `tools/table.py` the tables;
`tools/core.sh`, `tools/self.sh`, `tools/train.sh`, `tools/errors.sh`, `tools/diagnostics.py` the safety checks; `tools/stock.sh` the runs on the released source. The Widgets command itself needs our Qt build tree. The scripts expect our folder layout and the variable `QT_ROOT` ([`../verify/README.md`](../verify/README.md)). `work/` and `raw/bin/` (compilers, built programs) are not published.
