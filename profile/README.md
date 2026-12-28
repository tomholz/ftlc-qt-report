# Where ftlc 0.4.28 spends its time building a Qt Widgets program

> **Read with [`../final/`](../final/README.md)**, the authority for times and for the baseline. This chapter was measured earlier and on a busier machine.
> - **`scratch_release` is our own code, not a cost of ftlc.** The "baseline" here contains `scratch_release` (in `src/front/sema_exprs.cpp`), a slow clean-up that our own fix for #203 added. Released ftlc does not contain it. It is 5.5% of analysis in the Widgets program and 21.8% in the application. Do not look for it in your source.
> - *Affected:* every other share of "baseline" analysis is too low because of it. As an *estimate*, divide by 0.945 (Widgets) or 0.782 (application): operator lookup is then about 46% in Widgets, the `operator co_await` line about 20% in the application. The columns "changed" are not affected (0.1%).
> - *Affected most:* in the application, the share of class template instances that declarations ask for (13.9%, section 10). Up to 7.7 points of it are our own clean-up.
> - *Superseded:* all seconds. Baseline without our clean-up: 32 s (Widgets) and 105 s (application). The ratio "2.29 times fewer instructions" becomes 2.08 (328 against 158 x 10^9).
> - *Answered since:* the `co_await` repair alone saves 16 s of 105 s.

Program: Qt Widgets hello world, one command, 664 C++ files and 144 precompiled objects, `-O3`, no cache.
Two compilers are compared:
- **baseline**, called "fixed" in script and file names and in the other chapters: 0.4.28 plus our correctness fixes ([`../patches/series/01-correctness-fixes.patch`](../patches/series/)). It is not the baseline of `final/`, which has our slow clean-up repaired. Released 0.4.28 cannot compile this program.
- **changed**, called "levers" in script and file names: baseline plus our speed changes ([`../patches/`](../patches/README.md), series 02 to 17), all switched on, including delayed function bodies (`FTLC_LAZYALL=3`: a body is analysed only when something uses it) and the header memo (`FTLC_HDRMEMO=1`: a header read again with the same macro state is skipped) (variable `ALL` in [`../verify/measuring/levers.sh`](../verify/measuring/levers.sh)). It has neither the `co_await` repair nor the template and memory changes of `final/`.

Everything below is **measured** unless marked *estimated*, *reading of the code* or *not checked*.

## Main results
1. **Analysis is one thread and about 70% of the baseline build. 43% of it is finding and ranking operator functions.** Another 5.5% is one line of `Parser::scratch_release`, **which is our own code** (see the note above), not a cost of ftlc.
2. **Declarations repeated from an earlier file are cheap to analyse: 1.6% of analysis**, although they are 19.1 of the 32.6 million tokens the parser passes. Skipping already works. Repeated headers cost time in the reader, not in analysis.
3. **Half of the reading phase is one function**, `src/front/preprocess.cpp:Preprocessor::note_dep`, called 124 million times.
4. Outside function bodies the largest parts are class template instances needed by declarations (12.5% of analysis), rebuilding call dispatchers after every file (6%), and everything else in declarations (4%).
5. **After our changes no single function is above 4% of analysis.** Four costs are left that look removable, at most about 12% of analysis together (section 6).
6. **In the whole application (993 C++ files) one line takes 15.5% of analysis**: `src/front/parser_impl.h:487` removes one token from the middle of the whole token array for every `operator co_await`. A one-pass version removes the cost and gives the same program (section 10; issue draft [73](../issues/73-co-await-token-erase.md)).
7. Two of the costs grow with the square of the input, and one with input times nesting depth. Each has a small reproducer without Qt (section 7).

## 1. Phases
Seconds. `scripts/phases.sh` (runs 1, 2) and `scripts/phases2.sh` (runs 3, 4); raw output `raw/phase-*.txt`. Bound to 8 performance cores, 6 back-end threads.

| | baseline 1 | 2 | 3 | 4 | changed 1 | 2 | 3 | 4 | threads |
|---|---|---|---|---|---|---|---|---|---|
| read and preprocess | 11.1 | 6.1 | 14.5 | 10.9 | 2.2 | 1.3 | 3.0 | 1.7 | 1 |
| parse and analyse | 31.8 | 26.8 | 34.9 | 32.1 | 9.9 | 8.3 | 12.7 | 10.2 | 1 |
| lower | 0.6 | 0.3 | 0.6 | 0.5 | 0.3 | 0.3 | 0.7 | 0.6 | mostly 1 |
| optimise and generate | 3.9 | 4.2 | 4.1 | 3.6 | 3.4 | 3.1 | 4.2 | 4.6 | 4.0 / 4.5 |
| write | 0.1 | 0.1 | 0.2 | 0.2 | 0.3 | 0.1 | 0.2 | 0.2 | 1 |
| wall | 47.8 | 37.6 | 54.9 | 47.7 | 16.5 | 13.4 | 21.1 | 17.8 | |
| CPU in user code | 52.5 | 46.6 | 55.5 | 51.5 | 25.3 | 24.3 | 28.0 | 26.5 | |
| CPU in the kernel | 16.6 | 10.3 | 17.4 | 14.2 | 7.6 | 4.0 | 11.4 | 7.7 | |
| page faults, millions | 3.0 | 1.8 | 2.4 | 2.1 | 1.1 | 0.6 | 1.4 | 1.0 | |
| user instructions, billions | | | 362.42 | 362.46 | | | 157.97 | 157.96 | |

**These times are inflated: other jobs were running** (load 3 to 12). On a quieter machine earlier the same day the same two binaries took 35.5-36.1 s (analysis 24.4-24.9 s) and 11.7 s (analysis 7.8 s). The instruction counts repeat to 0.02% and give the fair ratio: **2.29 times fewer instructions**.
Kernel time is a fifth to a quarter of all CPU time and rises with the page-fault count. The arena asks for huge pages (`src/support/support.cpp:map_aligned_chunks`); that they were often unavailable is *not checked*.
"Threads" is the mean number of threads running user code, from the samples (`raw/threads.txt`). The `work` figure of `--time` is ftlc's own estimate, not a measurement: it is identical in every run.

## 2. How the profile was made
`perf record -e cpu-clock:u -F 997`, frame-pointer call stacks, on builds of the same sources with `-g -fno-omit-frame-pointer` and `FTLC_SYMS=1`. Two runs per compiler, 50,000-58,000 samples each for the baseline and 26,000 for the changed compiler. The programs they produce are byte-identical to those of the normal compilers.
Limits: user code only, so kernel time is not in the shares. Shares agree between runs to about 1 point (3.4 points for the operator group) although wall time did not. About 1.5% (baseline) and 3% (changed) of analysis samples have stacks deeper than perf records and are listed as "cut off".

## 3. Flat profile
### Baseline, top 30 by self time (share of analysis; whole-build list in `raw/flat-fixed.txt`)

| Self | Function |
|---|---|
| 8.76% | `src/front/sema_overload.cpp:Parser::adl_cands` |
| 7.29% | `src/front/sema_overload.cpp:append_chain<lambda>` |
| 5.47% | `src/front/sema_exprs.cpp:Parser::scratch_release` (**our own code, not in released ftlc**) |
| 4.67% | `src/front/sema_overload.cpp:lambda in Parser::deleted_operator_check (front/sema_overload.cpp:2675)` |
| 3.62% | `src/front/sema_overload.cpp:Parser::conv_seq` |
| 2.94% | `src/front/sema_overload.cpp:Parser::user_operator_found` |
| 2.89% | `src/front/sema_overload.cpp:lambda in Parser::keep_operand_matches (front/sema_overload.cpp:4755)` |
| 2.82% | `src/front/sema_overload.cpp:Parser::pick_ranked` |
| 2.28% | `src/front/sema_overload.cpp:Parser::deleted_overload_check` |
| 2.26% | `src/front/sema_overload.cpp:Parser::same_signature_from` |
| 1.85% | `src/front/parser.cpp:lambda in Parser::link_earlier_unit_instance (front/parser.cpp:1887)` |
| 1.66% | `library: __ftl_assoc<Ftl::Func*,__ftl_none,__ftl_otable<Ftl::Func*,__ftl_none,hash<Ftl::Func*>,equal_to<Ftl::Func*>,boo` |
| 1.22% | `src/front/sema_classes.cpp:Parser::access_classes` |
| 1.10% | `src/front/sema_exprs.cpp:Parser::same_type` |
| 1.06% | `src/front/sema_funcptr.cpp:Parser::build_fn_dispatchers` |
| 1.04% | `library: __ftl_alloc` |
| 1.02% | `src/support/common.h:Ftl::Interner::find_in_layers` |
| 0.93% | `src/front/sema_overload.cpp:Parser::deleted_operator_check` |
| 0.89% | `library: memcpy` |
| 0.85% | `src/front/parser.cpp:Parser::reads_have` |
| 0.82% | `src/front/sema_exceptions.cpp:collect_calls` |
| 0.80% | `src/front/sema_templates.cpp:Parser::type_key_to` |
| 0.73% | `src/front/parser_impl.h:Parser::fn_hidden` |
| 0.69% | `src/front/sema_overload.cpp:Parser::declare_func_impl` |
| 0.61% | `src/front/sema_funcptr.cpp:Parser::build_fp_wide` |
| 0.59% | `src/front/parser_state.cpp:Parser::declare` |
| 0.58% | `src/front/sema_overload.cpp:lambda in Parser::conv_seq (front/sema_overload.cpp:1384)` |
| 0.57% | `library: free` |
| 0.56% | `src/front/parser_impl.h:Parser::Parser` |
| 0.56% | `library: __ftl_otable<Ftl::Func*,long,hash<Ftl::Func*>,equal_to<Ftl::Func*>,bool:0,bool:1>::insert` |

### Changed compiler, top 30 by self time (share of analysis; whole-build list in `raw/flat-levers.txt`)

| Self | Function |
|---|---|
| 3.93% | `src/front/sema_overload.cpp:Parser::conv_seq` |
| 3.78% | `src/front/sema_overload.cpp:Parser::declare_func_impl` |
| 2.61% | `src/front/sema_overload.cpp:Parser::adl_cands` |
| 2.50% | `src/front/sema_overload.cpp:Parser::op_row` |
| 2.19% | `src/front/sema_overload.cpp:Parser::pick_ranked` |
| 1.63% | `src/front/sema_exceptions.cpp:collect_calls` |
| 1.60% | `src/support/common.h:Ftl::Interner::find_in_layers` |
| 1.60% | `src/front/sema_overload.cpp:Parser::deleted_overload_check` |
| 1.42% | `src/front/parse_decls.cpp:Parser::declarator` |
| 1.24% | `library: __ranges_obj_contains_t::operator()` |
| 1.18% | `library: memcpy` |
| 1.10% | `src/front/parser_state.cpp:Parser::declare` |
| 1.07% | `src/front/parser_state.cpp:Parser::lookup_scopes` |
| 1.06% | `src/front/sema_classes.cpp:Parser::friend_spec_ok` |
| 1.05% | `src/front/parse_decls.cpp:Parser::decl_spec_impl` |
| 1.02% | `src/front/sema_classes.cpp:Parser::class_body` |
| 0.99% | `src/front/parse_exprs.cpp:Parser::primary_full` |
| 0.98% | `src/front/parser_impl.h:Ftl::LazyStringMap<Ftl::Type*>::find` |
| 0.92% | `src/front/sema_classes.cpp:Parser::access_classes` |
| 0.86% | `src/front/sema_templates.cpp:Parser::parse_template_arg_list` |
| 0.80% | `library: free` |
| 0.78% | `src/front/sema_overload.cpp:Parser::op_never` |
| 0.69% | `src/front/sema_templates.cpp:Parser::instantiate_class` |
| 0.68% | `src/front/sema_overload.cpp:Parser::op_candidates` |
| 0.65% | `library: __ftl_vec_reserve` |
| 0.64% | `src/front/parser_impl.h:Parser::packs_of` |
| 0.63% | `src/front/parser_impl.h:Parser::fn_hidden` |
| 0.61% | `src/front/sema_classes.cpp:lambda in Parser::default_ctor_deleted_by_parts (front/sema_classes.cpp:6267)` |
| 0.61% | `src/front/parser_impl.h:Parser::Parser` |
| 0.61% | `src/front/sema_overload.cpp:Parser::methods_named` |

Over the whole build of the changed compiler, threads other than the main one use 49% of the user CPU time and no function is above 2.2% (`src/ir/simplify.cpp:dead_code`).

## 4. Analysis by subsystem
Each sample goes to the innermost named activity; ranking of candidates goes to the operator or call that asked (`scripts/groups.py` has the exact function list). Percent of that compiler's own analysis time.

| Subsystem | baseline | changed |
|---|---|---|
| operator lookup and overload resolution | 43.2% | 19.6% |
| statements and expressions | 9.4% | 16.8% |
| scratch expressions of requires-expressions (**our own code**: `scratch_release`) | 5.5% | 0.1% |
| function pointer and virtual dispatchers | 5.1% | 1.5% |
| declaring functions: finding the earlier declaration | 4.9% | 6.9% |
| implicit conversions | 4.3% | 2.2% |
| declaration parsing | 3.8% | 8.6% |
| call overload resolution | 3.7% | 7.5% |
| template arguments and instance names | 2.8% | 5.0% |
| name lookup | 2.6% | 4.8% |
| class template instantiation (rest) | 2.1% | 5.1% |
| friends and access checks | 1.9% | 2.5% |
| class body (not a template instance) | 1.7% | 3.9% |
| template argument deduction | 1.7% | 2.9% |
| other | 1.5% | 2.0% |
| file views: what this file may see | 1.3% | 1.0% |
| exceptions: can this function throw | 1.0% | 2.1% |
| constraints and concepts | 0.7% | 1.3% |
| enums | 0.7% | 1.6% |
| constant evaluation | 0.6% | 2.1% |
| function template instantiation (signature) | 0.5% | 1.2% |
| end of program | 0.5% | 0.6% |
| class layout, vtables, implicit members | 0.4% | 0.1% |
| end of each file: bookkeeping | 0.2% | 0.7% |

## 5. Analysis by place
For this the parser was given marker functions that show up in the call stack: one per kind of declaration, owner, and first or repeated (`scripts/apply_tags.py`). "Repeated" means the same file, line and column started a declaration in an earlier file of the command. Two runs each, `raw/where-*.txt`.

| Share of analysis | baseline | changed |
|---|---|---|
| inside function bodies (including templates they instantiate) | 72.4% | 67.1% |
| declarations seen for the first time | 14.7% | 21.3% |
| declarations repeated from an earlier file | **1.6%** | 0.6% |
| building virtual and function pointer dispatchers | 6.2% | 1.9% |
| end of program: which functions can throw | 1.0% | 2.3% |
| parser set-up, attributes, end of file, end of program | 2.4% | 3.7% |
| stack cut off | 1.6% | 3.1% |

**The part outside bodies**, declarations only (16.3% baseline, 21.9% changed):

| | baseline | changed |
|---|---|---|
| instantiating a class template of ftlc's standard library | 7.1% | 6.9% |
| instantiating a class template of Qt | 3.7% | 6.4% |
| instantiating a class template of a bundled library | 1.7% | 2.0% |
| the declaration itself | 3.8% | 6.6% |

So three quarters of the declaration cost is template instances that class definitions ask for. In the baseline operator lookup is again the largest activity there (5.6 of 14.5 points, first run).

**How often declarations repeat** (`raw/tag-*-1.txt`):

| | first time | repeated |
|---|---|---|
| baseline: declarations | 65,711 | 228,927 |
| baseline: tokens | 13.5 million | 19.1 million |
| changed: declarations | 65,890 | 46,995 |
| changed: tokens | 13.7 million | 2.6 million |

**Whole application:** profiled separately, see section 10.

**Cross-check with a clock around each body** (`scripts/bodies.sh`, the changed compiler with a timer around each body, one run each, `raw/bodies-*.txt`):

| | analysis | bodies the program uses | bodies it never uses | outside bodies |
|---|---|---|---|---|
| all switches off (baseline behaviour) | 33.4 s | 12.5 s (37%) | 11.6 s (35%) | 9.3 s (28%) |
| all switches on except delayed bodies | 14.0 s | 4.8 s (34%) | 4.4 s (31%) | 4.9 s (35%) |

This agrees with the samples (72.4% in bodies).

## 6. The top costs, one by one
Counts are per build of the Widgets program (`scripts/apply_counts.py`, `raw/counts-*.txt`). The "why" column is our reading of the code; the counts check it.

| Cost | Baseline share | Changed share | Count | Why |
|---|---|---|---|---|
| Operator candidates: `src/front/sema_overload.cpp:Parser::adl_cands`, `append_chain`, `Parser::keep_operand_matches` | 43.2% (whole operator group) | 19.6% | 233,795 operator lookups walk 251 million chain entries in `append_chain`; 28.8 million candidates tested; 46 million `conv_seq` calls (6.3 million changed) | Linear scan: each use of an operator copies and tests all overloads of that name. Reported as #493 |
| Deleted operators: `Parser::deleted_operator_check` | 5.6% self | replaced | 22,776 calls test 24.8 million functions | Same pattern: every deleted overload of the name, each time |
| `src/front/sema_exprs.cpp:Parser::scratch_release` | 5.5% | 0.1% | 37,930 releases scan 1,138 million entries of `exc_calls_` | **Our own code, added by our fix for #203; not in released ftlc.** Linear scan of all pending calls to drop the few just added. All the samples are on the `erase_if(exc_calls_, ...)` line |
| `src/front/sema_funcptr.cpp:Parser::build_fn_dispatchers`, `build_fp_wide` | 5.3% | 1.6% | 2,382 calls visit 731,391 dispatchers and hash 6.8 million functions (changed: 12 calls) | Repeated work: runs for every C++ file over all dispatchers so far. Quadratic in files |
| `src/front/sema_overload.cpp:Parser::declare_func_impl` | 4.2% | 5.2% | 29,513 searches pass 15.4 million functions, 522 each (changed: 12,868 and 10.8 million) | Linear scan of `td->plain` for an equal signature, when the name also has a library template (`operator==`, ...). A table by signature would remove it |
| `src/front/parser.cpp:Parser::link_earlier_unit_instance` | 1.9% | 0.2% | 27,680 calls scan 7.1 million instances | Linear search for the key of an instance among all instances of its template |
| `src/front/sema_classes.cpp:Parser::access_classes`, `friend_spec_ok` | 2.2% | about 3% | 35,665 calls test 4.0 million classes (changed: 29,225 and 1.9 million) | Every class that befriends the name is tested on each access check; `friend_spec_ok` parses the friend's type again each time. Result could be kept |
| `src/front/parse_decls.cpp:Parser::enum_spec`, the loop over `member_shadows_`, `tu_local_`, `group_local_` | 0.5% | 1.3% | 14,194 enums scan 137 million entries, 9,655 each | Linear scan per unscoped enum. Quadratic |
| `Parser::finish_exceptions`, `collect_calls` | 1.5% | 3.1% | not counted | Walks every function body once at the end. Looks inherent |
| Class template instances | 29% including all nested work | 40% including all nested work | 240,818 instances, all distinct (changed: 219,214) | No repeated work found. 19% of the instances are `disjunction` and its helper `__ftl_junc` (`src/rt/prelude/type_traits.hpp`), so a built-in form could avoid many of these 45,000; the time saved is *not checked* |

**Reading phase, baseline** (`raw/read-and-kernel.txt`): `Preprocessor::note_dep` is 49-50% of it, and 97% of that comes from `Preprocessor::share_read`. When a header is reused, every macro test it once made is replayed into each header still open: 33,314 reuses replay 123.7 million tests. This is repeated work of the header-sharing feature itself. With `FTLC_HDRMEMO=1` the changed compiler's main-thread user time for reading falls from 6.0-6.4 s to 0.6-0.8 s.

**What is left to do after our changes** (removable by our reading, shares of the changed compiler's analysis): the signature scan in `declare_func_impl` (up to 5.2%), access checks (about 3%), rebuilding the operator index (`Parser::op_row`, 2.5%: the index is thrown away 5,415 times and 1.38 million rows are made again), the enum scan (1.3%). *Estimated* total: at most about 12% of analysis. The rest is spread over ordinary parsing, overload resolution and instantiation.

## 7. Reproducers without Qt
Released 0.4.28, `repro/run.sh`, bound to one core, two runs each, `raw/scaling.txt`; profiles in `raw/scaling-profile.txt` confirm the function.

| Case | Size | Time of the phase |
|---|---|---|
| `dispatch`: n files with 10 function pointer types each | 200 / 400 / 800 files | analysis 46-47 / 262-341 / 1350-1599 ms |
| `depth`: a header with 20,000 `#ifdef`, nested n deep, read by two files | 10 / 40 / 160 levels | reading 36-149 / 164-179 / 1331-1893 ms (noisy) |
| `enums`: one class with n enums of 20 names | 500 / 1000 / 2000 / 4000 enums | analysis 13 / 48 / 211-222 / 784-877 ms |

`dispatch` and `enums` grow fourfold or more per doubling. `depth` grows about 8 to 10 times from 40 to 160 levels. In `depth`, 29% is `OpenRead::~OpenRead`, freeing the same records.

## 8. Time by owner of the code
Widgets program, function bodies, share of analysis, owner of the innermost body:

| | baseline | changed |
|---|---|---|
| Qt, ordinary functions | 23.0% | 25.6% |
| Qt, template instances | 18.4% | 33.1% |
| bundled libraries (HarfBuzz, FreeType, ...), template instances | 15.2% | 3.3% |
| bundled libraries, ordinary functions | 6.1% | 1.5% |
| ftlc's standard library | 8.0% | 3.0% |

Declarations outside bodies: Qt 14.0%, bundled libraries 2.3% (baseline). System headers are below 0.15%, because ftlc's own library replaces them.

Whole application, bodies only. This uses an **existing** dump of the changed compiler *without* delayed bodies (`FTLC_REACH=2a`), 607,958 bodies, 19.1 s of 34.7 s analysis. The dump has no file names, so owners are guessed from function names (`scripts/owners_app.py`, `raw/owners-app.txt`):

| Owner | Time | Share | Of which never used by the program |
|---|---|---|---|
| Qt | 7.5 s | 39% | 3.1 s |
| glaze (JSON library) | 7.1 s | 37% | 6.5 s |
| C and C++ libraries recognised by prefix | 2.3 s | 12% | 1.7 s |
| the rest | 1.4 s | 7% | 0.3 s |
| ftlc's standard library | 0.9 s | 5% | 0.5 s |

One glaze function template, `glz::detail::combined_entry_element`, is 5.3 s of the 7.1 s.

## 9. Earlier claims, checked
- "About half of parse and analysis is operator lookup": **roughly right, a little high**: 43.2% (runs: 41.5 and 44.9). Adding the time of our own `scratch_release` that operator lookups trigger (42% of its 5.5%) gives 45.5%; that part is not a cost of ftlc.
- "A third of analysis goes to bodies the program never uses": **confirmed**, 35% (one run).
- "Repeated headers may explain the unknown part of analysis": **wrong for this program**, 1.6%.
- "glaze costs almost as much as all of Qt" in the application: **confirmed** for body analysis, 7.1 against 7.5 s.
- "Half of analysis is outside bodies" in the application: **roughly right** (44% to 53%, section 10); 28% in this program. The guess that dispatcher rebuilding explains the difference was **wrong**: most of it is one line in the parser's constructor.

## 10. The whole application
A Qt desktop application with Qt, glaze, spdlog and other libraries: 993 C++ and C files and 1,153 precompiled objects in one command, about 87 million tokens passed by the parser. Same method as above, with the marker functions, **one run per compiler**. The built programs were not run. Script `scripts/record_app.sh`; outputs `raw/app-*.txt`.
Three compilers: baseline, changed, and **baseline + one-pass** (baseline with only the `operator co_await` repair described below, `repro/coawait.diff`).

**Result: dispatcher rebuilding does not explain why so much of the application's analysis is outside function bodies. One line in the parser's constructor does.**

| Share of analysis | Widgets, baseline | application, baseline | application, baseline + one-pass | application, changed |
|---|---|---|---|---|
| inside function bodies | 72.4% | **47.4%** | 64.0% | 49.8% |
| stack cut off (place unknown) | 1.6% | 8.3% | 3.2% | 5.1% |
| **outside function bodies** | **26.0%** | **44.3%** | **32.8%** | **45.1%** |
| - parser set-up | 1.1% | **16.3%** | 1.2% | 11.6% |
| - class template instances asked for by declarations | 12.5% | 13.9% | 15.1% | 8.0% |
| - the declaration itself | 3.8% | 4.2% | 4.9% | 11.2% |
| - function pointer dispatchers | 5.1% | 6.8% | 7.9% | 7.5% |
| - virtual call dispatchers | 1.1% | 0.7% | 0.9% | 0.2% |
| - end of program: which functions can throw | 1.0% | 1.1% | 1.0% | 3.2% |
| - the rest | 1.3% | 1.3% | 1.6% | 3.4% |

**Part of the "class template instances" row is our own code.** In the application's baseline, 7.7 of the 18.1 points for declarations (that row and the next) are `scratch_release`, and another 12.2 points sit inside function bodies (`raw/app-where-fixed.txt`, "scratch expressions"). In Widgets it is 1.6 and 4.3 points. So the instances themselves cost clearly less than 13.9%.
Declarations repeated from an earlier file are 3.2% of the application's baseline analysis (same file).

Rounded, so columns can miss their sums by 0.1 or 0.2. In the application's baseline run 84% of the cut-off stacks still show a statement or block, so most of them probably belong inside bodies (*estimated*).

**The difference from the Widgets program is 18.3 points.** Parser set-up accounts for 15.2, declarations for 1.8, dispatchers for 1.3. Dispatchers cost 7.6 s of processor time in the application against 2.0 s in Widgets, so they grow with the program, but their share hardly changes. Nine tenths of that is function pointer dispatchers.

**The line.** The constructor `Parser::Parser` renames `operator co_await` to an internal name and drops the second token with `toks_.erase(...)`. Each removal moves every later token of the whole program. It is 15.5% of the application's analysis, 15.9 s in this run. Released 0.4.28 has the same line. The changed compiler has it too, at 9.3% (2.0 s); it was not checked why it is cheaper there, a likely reason is that repeated headers are skipped before this point.
- Reproducer: `repro/run.sh coawait 50 200 800`, classes with `operator co_await` in front of 2 million tokens. Released 0.4.28 needs 0.7, 2.4 and 7.9 s of analysis; the same file with `operator+` needs 0.2 to 0.3 s.
- Repair tried: note the positions and close the gaps in one pass after the loop. The symbolised baseline goes from 0.5, 2.0 and 7.7-8.8 s to 0.06 s for all three sizes. Reproducer output is byte-identical; the application differs only in 4 bytes of an embedded build time. ftlc's own test suite was *not* run on it.

**Phases, seconds. Taken on a loaded machine, with the profiler and the marker functions; one run each.** 24 hardware threads, 12 back-end jobs, memory cap 19,500 MB without swap (not reached).

| | baseline | baseline + one-pass | changed |
|---|---|---|---|
| read and preprocess | 17.7 | 17.9 | 5.5 |
| parse and analyse | 114.8 | 76.7 | 27.0 |
| lower | 1.8 | 1.5 | 1.0 |
| optimise and generate | 13.9 | 11.0 | 10.2 |
| write | 1.4 | 1.3 | 1.2 |
| wall | 151.6 | 109.9 | 46.1 |
| CPU in user code / kernel | 186.9 / 54.9 | 145.8 / 45.0 | 89.8 / 27.1 |
| peak memory, GiB | 18.41 | 18.40 | 16.05 |
| load average before / after | 2.7 / 7.3 | 16.8 / 4.0 | 3.9 / 3.5 |

**Do not read 114.8 against 76.7 s as the gain of the repair.** The line itself took 15.9 s. The other 19 s or so of processor time is the same work running slower in the first run. An earlier unprofiled baseline run took 88.4 s for analysis. (Measured since: the repair alone takes the whole build from 105 to 89 s, [`../final/`](../final/README.md) section 2.) Shares are safer than seconds here, but they also carry this noise: one run each.

**What is left after our changes:** no cost stands out as in the baseline. The largest are the `operator co_await` line (9.3%), function pointer dispatchers (7.5%) and declarations repeated from an earlier file (7.7%, against 0.6% in the changed Widgets build).

### Baseline, application: top 30 by self time (share of analysis)

| Self | Function |
|---|---|
| 21.78% | `src/front/sema_exprs.cpp:Parser::scratch_release` (**our own code, not in released ftlc**) |
| 16.07% | `library:memcpy` |
| 6.69% | `src/front/sema_overload.cpp:Parser::adl_cands` |
| 4.05% | `src/front/sema_overload.cpp:append_chain<lambda>` |
| 2.82% | `src/front/sema_overload.cpp:Parser::conversion_functions` |
| 1.93% | `src/front/sema_funcptr.cpp:Parser::build_fn_dispatchers` |
| 1.57% | `src/front/sema_overload.cpp:Parser::user_operator_found` |
| 1.50% | `src/front/sema_overload.cpp:lambda in Parser::deleted_operator_check (front/sema_overload.cpp:2675)` |
| 1.36% | `src/front/sema_overload.cpp:Parser::conv_seq` |
| 1.32% | `src/front/sema_overload.cpp:lambda in Parser::keep_operand_matches (front/sema_overload.cpp:4755)` |
| 1.26% | `src/front/sema_overload.cpp:Parser::deleted_overload_check` |
| 1.18% | `src/front/sema_overload.cpp:Parser::pick_ranked` |
| 1.15% | `src/front/parser.cpp:lambda in Parser::link_earlier_unit_instance (front/parser.cpp:1888)` |
| 1.13% | `src/front/sema_overload.cpp:Parser::same_signature_from` |
| 0.88% | `library:__ftl_assoc<Ftl::Func*,__ftl_none,__ftl_otable<Ftl::Func*,__ftl_none,hash<Ftl::Func*>,equal_to<Ftl::Func*>,boo` |
| 0.87% | `src/front/sema_classes.cpp:Parser::access_classes` |
| 0.84% | `src/front/sema_templates.cpp:Parser::type_key_to` |
| 0.83% | `src/front/sema_exceptions.cpp:collect_calls` |
| 0.72% | `library:__ftl_alloc` |
| 0.67% | `src/front/sema_overload.cpp:Parser::declare_func_impl` |
| 0.67% | `src/front/sema_exprs.cpp:Parser::same_type` |
| 0.65% | `src/support/common.h:Ftl::Interner::find_in_layers` |
| 0.65% | `src/front/sema_funcptr.cpp:Parser::build_fp_wide` |
| 0.57% | `src/front/sema_overload.cpp:Parser::best_conversion` |
| 0.55% | `src/front/lint.cpp:Parser::declarator` |
| 0.48% | `library:__ftl_otable<Ftl::Func*,long,hash<Ftl::Func*>,equal_to<Ftl::Func*>,bool:0,bool:1>::insert` |
| 0.43% | `src/front/parser_state.cpp:Parser::declare` |
| 0.40% | `src/front/parse_decls.cpp:Parser::decl_spec_impl` |
| 0.39% | `src/front/parser_impl.h:Parser::Parser` |
| 0.38% | `library:__ranges_obj_contains_t::operator()` |

`memcpy` is the `operator co_await` line (15.5 of 16.1 points). `scratch_release`, **our own code and not a cost of released ftlc**, is much heavier than in Widgets (21.8% against 5.5%); nearly all of it is one line, `src/front/sema_exprs.cpp:39`, which goes through the whole list of calls that may throw after each requires-expression.

### Changed compiler, application: top 30 by self time (share of analysis)

| Self | Function |
|---|---|
| 10.63% | `library:memcpy` |
| 3.96% | `src/front/sema_overload.cpp:Parser::conversion_functions` |
| 2.04% | `src/front/sema_funcptr.cpp:Parser::build_fn_dispatchers` |
| 2.00% | `src/front/sema_overload.cpp:Parser::declare_func_impl` |
| 1.93% | `src/front/lint.cpp:Parser::declarator` |
| 1.68% | `src/front/sema_overload.cpp:Parser::conv_seq` |
| 1.64% | `src/front/sema_exceptions.cpp:collect_calls` |
| 1.48% | `src/support/common.h:Ftl::Interner::find_in_layers` |
| 1.39% | `src/front/sema_overload.cpp:Parser::adl_cands` |
| 1.29% | `src/front/parser_state.cpp:Parser::declare` |
| 1.26% | `src/front/parse_decls.cpp:Parser::decl_spec_impl` |
| 1.21% | `library:__ranges_obj_contains_t::operator()` |
| 1.18% | `src/front/sema_overload.cpp:Parser::op_row` |
| 1.09% | `src/front/sema_overload.cpp:Parser::pick_ranked` |
| 1.06% | `src/front/sema_templates.cpp:Parser::type_key_to` |
| 0.99% | `src/front/parser_impl.h:Parser::Parser` |
| 0.94% | `src/front/parser_impl.h:Parser::packs_of` |
| 0.92% | `library:free` |
| 0.92% | `src/front/sema_overload.cpp:Parser::best_conversion` |
| 0.88% | `src/front/sema_overload.cpp:Parser::deleted_overload_check` |
| 0.83% | `src/front/parse_exprs.cpp:Parser::primary_full` |
| 0.75% | `src/front/parser_state.cpp:Parser::lookup_scopes` |
| 0.72% | `src/front/sema_classes.cpp:Parser::attrs_in` |
| 0.69% | `src/front/sema_funcptr.cpp:Parser::build_fp_wide` |
| 0.64% | `src/front/sema_classes.cpp:Parser::access_classes` |
| 0.63% | `src/front/sema_templates.cpp:Parser::parse_template_arg_list` |
| 0.62% | `src/front/parse_decls.cpp:Parser::decl_spec` |
| 0.60% | `library:__ftl_hash_long` |
| 0.60% | `src/front/parser.cpp:Ftl::strip_attributes` |
| 0.60% | `src/front/parser_state.cpp:Parser::lookup_ns` |

## 11. What we would do next
Take the `operator co_await` repair and run ftlc's tests on it; index `td->plain` by signature; remember `friend_spec_ok` results; repeat sections 1 and 10 on an idle machine.
