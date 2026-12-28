# Issue drafts from this investigation (73 to 86)

> **Status, 2026-12-28.** Posted as issues: 73 is #864, 74 is #863, 75 is #865, 76 is #866, 78 is #868, 79 is #867, 80 is #869, 84 is #862. Posted as comments: 77 on #391, 81 on #386, 85 on #393. Not posted: 82 (probably covered by #359), 83 (#92 already has such examples), 86 (#132 is closed as tracked in #90). The text below is the state before posting, after a duplicate search on GitHub found nothing.

> **Read with [`../final/`](../final/README.md)**, which measured the patches of drafts 73, 74 and 75 on the whole application: 16 s, 5 to 6 s and 0.6 GiB, and 0.3 GiB.

Words used here. **Drafts 73 to 86** are our own file numbers, not GitHub issues; numbers with `#` are issues of `rysana-os/ftlc`. **"Released"** is ftlc 0.4.28 as published. **"Local fixes"** in the drafts are our correctness fixes ([`../patches/series/`](../patches/README.md), patch 01), without which 0.4.28 cannot compile Qt.

**Result:** 8 new issues to post, 5 comments on existing issues, and 1 probable duplicate. Everything reproduces on the released ftlc 0.4.28 without any patch. Three findings do not get a draft (see "Dropped").
Nothing was posted. The related issue numbers come from our own list of filed issues; GitHub was not searched for duplicates.

| Draft | Kind | Evidence | Related | Patch | Recommendation |
|---|---|---|---|---|---|
| 73 `operator co_await` token erase | compile time | measured, 3 sizes, 2 runs; cause confirmed by the change | none found | yes | **post**. Largest gain for the smallest change: 7.62 s to 0.08 s |
| 74 `constexpr auto` variable template | rejects valid code (internal error), compile time, memory | measured, as 73 | #202 (same message, other cause) | yes | **post** |
| 75 `__type_pack_element` | compile time, memory | measured, as 73 | none found | yes | **post** |
| 76 function pointer dispatchers after every C++ file | compile time | measured, as 73 | #139 (memory, C files) | yes, partial | **post**. #139 is closed but still fails |
| 77 virtual dispatchers, larger sizes | memory, compile time | measured; second run for 200 and 400 only | #391 | no safe one | **comment on #391** |
| 78 `static` declaration in a header | compile time, memory | measured, 2 runs; cause read in the source, no change tried | #120, #214, #405 (wrong results near it) | no | **post**, low priority |
| 79 friend access checks | compile time | measured, as 73 | none found | yes | **post**. ftlc is slower than g++ here |
| 80 enums in a class | compile time | measured, as 73 | none found | yes | **post**, low priority: 0.5% of analysis in the Widgets program |
| 81 `#if 0` before an include guard | rejects valid code | measured; the change of #386 repairs it | #386 | the one in #386 | **comment on #386** |
| 82 C++26 pack indexing | wrong result, rejects valid code | measured | #359 | no | **compare with #359 first**; at most a comment |
| 83 instance made too early | wrong result, no message | measured | #92 (also #184) | no | **comment on #92** |
| 84 `int (n::B<int>::*p)()` in a function | rejects valid code | measured; cause confirmed by the change | none found | yes | **post**. New, found by accident while testing 76 |
| 85 macro tests and include depth | compile time, memory | measured, 2 runs; the second was slower (1.27 s, not 0.56 s, at depth 160) | #393 | no | **comment on #393**, which already covers it |
| 86 C headers on 0.4.28 | compile time, memory | measured | #132 | no | **comment on #132**, or report only. #132 is closed but still fails |

## Decisions
- **Headers read again ([`../reproducers/`](../reproducers/README.md) section 1) is split.** The four cases have different causes. The `static` case is new (78). C files are #132 (86). Headers without a guard are left out: ftlc needs a guard or `#pragma once` to reuse a header, so this looks intended. The circle case is dropped, see below.
- **Dispatchers (section 4 there) is split** because the code for function pointers (76) and virtual functions (77) is separate, and #391 already covers the second.
- **`inactive-if-before-guard` is #386, not a new bug.** Reduced from six files to four small ones. The message in the original (`redefinition of 'C2'`) is a consequence of the lost macro.
- **`early-concept` is #92, and needs no concept.** The smallest case is a plain static member.

## Dropped
| Finding | Why |
|---|---|
| Headers that include each other in a circle | No focused reproducer. Two smaller designs (one header pair, and a ring of N headers) showed no extra cost. A smaller version of the random graph gives only 0.06 s to 0.09 s for 400 files. The factor 2 in `../reproducers/` stands for its own input. Report only |
| Trees kept until all IR exists ([`../memory/`](../memory/README.md) section 6) | No Qt-free program shows a gain. For 40,000 small functions, freeing trees while lowering takes the size after lowering from 846 to 644 MB, but the peak comes later, during optimization, and does not fall (1,046 and 1,105 MB). For a constant table with 2 million numbers the peak does not change either (358 MB), and ftlc needs less memory there than g++ (292 against 397 MB with the release). Report only |
| Overloads of a name that also names a function template (`declare_func_impl`) | Reproduces and is quadratic (12,000 overloads: 1.26 s, 0.20 s with a signature hash), but g++ needs 4.23 s, and without the template ftlc is as slow (1.55 s) and the patch does not help. Report only |

## Corrections to other parts of the report
The chapters concerned now carry a note.

1. **`scratch_release` is not a cost of released ftlc.** The function exists only in our own correctness patch; the 0.4.28 source does not contain it. [`../profile/`](../profile/README.md) measured it at 5.5% (Widgets) and 21.8% (application) of the analysis of its "baseline". These shares must not be presented as something ftlc's maintainer can change, and the other shares of that baseline are a little too low for the release.
2. **"Build each dispatcher once, after the last file" is not safe as a simple change.** [`../reproducers/`](../reproducers/README.md) suggested it, unchecked. I checked it: all small programs are correct and memory falls a lot (800 classes in 800 files: 3,534 to 275 MB), but the Widgets program no longer compiles (`use of undeclared identifier 'qDeleteAll'` and one more error, `raw/widgets-dispatchers-with-last-file.txt`). Both dispatcher kinds were changed in that run; which one causes the errors was not checked. Doing it only for `build_fp_wide` (76) is safe as far as tested.
3. The enum scan needs a class. Enums at namespace scope are not affected.

## How it was checked
- `scripts/verify.py` takes the code blocks out of the finished drafts, writes the files into new empty directories, runs the commands as written with the released compiler, compares quoted error messages with the output, and applies each reference patch to the clean source (dry run). All pass: `raw/verify.txt`. Drafts 77 and 86 use the generator of the issue they comment on (`repro-77/`, `repro-86/`).
- Tables: best of 3 for ftlc, usually one run for g++ 16.2.1, always one compiler at a time. The printed output of the first run was not saved. `scripts/bench_all.sh` repeats the main ftlc columns: `raw/bench-second-run.txt`. The second run agrees within about 20% except for times below 0.1 s, draft 85 (see table) and two loaded values of the changed compiler (73 with N = 200: 0.20 s; 79 with 3,000: 0.15 s).
- Under load, single runs in `raw/verify.txt` can be about twice as slow as the tables. Memory values repeat.
- Bug drafts and draft 74: g++ 16.2.1 accepts the programs with `-pedantic-errors` and they give the expected result (`-std=c++23`; draft 82 with `-std=c++26`).
- Patches: `scripts/safety.sh` compares compilers built from the clean source with and without each change. ftlc's own source and the 51 programs of `src/tools/train` (alone and with a second file) are byte-identical for all reference patches: `raw/byte-comparison.txt`. **ftlc's own tests were not run; the release does not include them.** QtCore and Widgets results quoted in 74, 75, 76 and 79 come from `../reproducers/` and `../patches/` and were not repeated here; the byte comparison of the Qt application in 73 comes from `../profile/`.
- Not checked: the patches of 80 and 84 on any Qt program.

## Files
`73-*.md` to `86-*.md`: drafts. `repro-NN/`: the same files, and `reference.patch`. `raw/`, `scripts/`: see above. `verify.py` runs with `FTLC` (folder of the released compiler) and `FTLC_SRC` (its clean source); the other scripts need our compiler builds in `work/`, which are not published. `<qt>` in raw outputs stands for our working folder.
