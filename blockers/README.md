# What stops released ftlc 0.4.28 from compiling Qt 6.12.1

> **Read with [`../final/`](../final/README.md).**
> - *Answered since:* the corrected #190 part has been used for the whole application. It is in the baseline of `final/`, which passes the application's own tests and rejects none of 1,000 generated programs.
> - *Affected:* "fixed" here still has the regression of section 3 and `scratch_release` (in `src/front/sema_exprs.cpp`), a slow clean-up that our own fix for #203 added. Released ftlc does not contain it. The second costs time; we know of no effect on what compiles or what programs print.

`<qt>` is the working folder of this project. "Stock" is the released 0.4.28 binary. "Fixed" is 0.4.28 with all our
correctness changes ([`../patches/series/01-correctness-fixes.patch`](../patches/series/)). Issue numbers and states come from local notes of 2026-12-27; live states were not checked.
#121, #122 and #147 were filed by others.
"Issue #116, second case" is the overloaded-operator case that we posted as a comment on #116.

## Result

| To compile and run, on our patched Qt sources | Needs, on top of stock 0.4.28 | Status |
|---|---|---|
| one QtCore test, and all 19 | **1 fix: #183** (+10 -7 lines) | measured: 19 of 19 print what the g++ build prints |
| the Qt Widgets program (808 inputs) | **6 fixes: #183, #119, #116, #116 second case, #125, #211** (+43 -10 lines) | measured: builds, runs, prints the same as with "fixed" |
| a real application (993 sources) | those 6, then #121/#147, #122, #184, #188, #202, #203 for its own files; not known whether that is all | partly measured, see section 6 |

- The six fixes are one patch, `patches/six-fixes-0.4.28.patch`. It applies to the 0.4.28 source with `patch -p1`.
  **`patches/issue-119.patch` and this patch contain the first version of our fix for #119, which rejects valid programs that the
  released compiler builds** (found 2026-12-29; corrected for 0.5.5 only: [`../update/0.5.5/fix119/`](../update/0.5.5/fix119/README.md)).
- **Five of the six are compile errors. The sixth, #211, is silent wrong code**: without it the Widgets program compiles
  with no message and crashes at start (exit 139).
- "Our patched Qt sources" matters. The Qt we compile carries 113 changed files (+588 -240 lines) and a force-included
  header of 333 lines. Unmodified Qt fails on more ftlc bugs, most of them not filed (section 5).
- Our full correctness patch is much larger than needed for Widgets. Several parts are obsolete on 0.4.28 (section 2).
- **Our correctness patch has a regression**: its #190 part makes "fixed" reject some valid programs that stock compiles. The six-fix
  patch does not contain that part. The cause is known and a correction is in `patches/` (section 3).
- None of the patches has been run on ftlc's own tests: the source we have does not contain them.

## 1. Every error of stock 0.4.28

### The 19 QtCore tests (measured, `raw/core19-stock28.txt`)
Each of the 19 stops with the same single error, `qdebug.h:654:34: invalid conversion from 'char' to 'const QMetaObject*'`
(#183). It hides nothing: with only the #183 fix, all 19 build and match g++. With the six-fix patch all 19 match too (`raw/core19-six-fixes.txt`).

### The Widgets program: 283 errors (measured, `raw/widgets-stock28.txt`)
The option `-ferror-limit=0` is set, so all errors are listed. ftlc says it suppressed some follow-on errors.
The count is error sites, not bugs: a header that is read again for many files reports the same line many times.

| Errors | Where | Representative message | Issue | Reproducer on stock 0.4.28 |
|---:|---|---|---|---|
| 243 | HarfBuzz: `operator~` 128, `operator\|=` 113, `operator\|` 2 | `call to 'operator~' is ambiguous` | #116 and #116 second case, both needed | `51-static-overload-mixed-c`, `53-static-operator-mixed-c`: still fail |
| 24 | `qdrawhelper_p.h` | `call to 'interpolate_rgba32f' is ambiguous` | #116 | same as above |
| 14 | 7 `call to 'operator==' is ambiguous`, 7 `invalid operands ... to binary 'operator=='` | `invalid operands 'QList<QShaderDescription::BlockVariable>' and ...` | #119 | `55-using-operator-two-files`: still fails |
| 1 | `qdebug.h:654` | `invalid conversion from 'char' to 'const QMetaObject*'` | #183 | `83-later-using-directive/min.cpp`: still fails |
| 1 | `hb-map.hh:140` | `call to deleted copy constructor of 'hb::unique_ptr<hb_set_t>'` | #125 | `59-decltype-member-address-instantiates`: still fails |

How the groups were found (measured, `raw/six-minus-one-widgets.txt`): the six-fix compiler was built again with one fix left out.

| Left out of the six | Errors that come back |
|---|---|
| #183 | 1 |
| #119 | 14 |
| #125 | 1 |
| #116 | 226: 202 operators and the 24 `interpolate_rgba32f` |
| #116 second case | 229, all operators |
| #211 | 0, but the program crashes at start |

- **No errors hide behind these.** With the five compile fixes there are 0 errors.
- 144 of the 808 inputs are precompiled `.o` files (81 C, 63 C++) that an earlier patched compiler had made. We made all 144 again with
  stock 0.4.28 (0 failures). Stock then gives the same 283 errors, and the six-fix compiler gives a byte-identical program.

Commands: `python3 scripts/core.py <compiler> <outdir>`, `scripts/widgets.sh <tag> <compiler>` (cap 8 GB).

## 2. Our correctness patch, part by part

The patch has 133 change regions. `scripts/groups.py` assigns each one to an issue and `scripts/variant.py` builds 0.4.28 with any
subset. With all groups on, the result is byte-identical to our "fixed" binary, so the split loses nothing.

"Still needed" was tested on the issue's own example: with "fixed" minus that part, and (where a patch file is named) with stock
plus only that part (`raw/matrix-leave-one-out.txt`, `raw/matrix-single-patches.txt`). Exceptions: #121/#147 and #122 were tested
only on glaze files, and #203 only on two JSON files of the application. `issue-185.patch` is kept for reference; stock passes its example.

### Still needed on 0.4.28
| Issue | What it fixes | Main place in the source | Patch |
|---|---|---|---|
| #183 | templates see functions through a later `using namespace` | `parser_state.cpp:using_visible`, namespace lookup in `sema_overload.cpp` | `issue-183.patch` |
| #119 | `using q::operator==;` splits the overload set of a header read again | `sema_overload.cpp`, declaration of functions | `issue-119.patch` |
| #116 | second `static` overload counted twice when a C file is linked | same, one line | `issue-116.patch` |
| #116 second case | the same for operators | `sema_overload.cpp`, after `adl_cands` | `issue-116c.patch` |
| #125 | `decltype(&C<T>::f)` instantiates the body | `parser.cpp:end_translation_unit`, `sema_funcptr.cpp:func_id` | `issue-125.patch` |
| #211 | **wrong code**: implicit virtual destructor compiled too early | `parser.cpp:end_translation_unit`, `sema_classes.cpp:build_dispatcher` | `issue-211.patch` |
| #216 | **wrong code**: call through `reinterpret_cast` function pointer does nothing | `sema_funcptr.cpp` (`abi_ref`), `sema_arith_ext.cpp` | not separated |
| #168 | **wrong code**: functions declared later in a header read again are visible | `parser_state.cpp:lookup_ns` | `issue-168.patch` |
| #169 | **wrong code**: an empty base overwrites another base's first byte | `sema_consteval.cpp` | `issue-169.patch` |
| #190 | **wrong code**: function template of another file takes part in a call | `sema_templates.cpp:deduce` | `issue-190.patch` (corrected, see section 3) |
| #188 | `using namespace std;` inside a namespace acts globally | `parser_impl.h:std_open` and its callers | `issue-188.patch` |
| #184 | `std::pair` of an incomplete type stays `explicit` | `sema_templates.cpp:settle_pair` | `issue-184.patch` |
| #138 | C struct member named `template` | `lexer.cpp` | `issue-138.patch` |
| #202 | "token stream capacity exceeded" | `parser_impl.h` | `issue-202.patch` |
| #212, #213, #214 | recursive `static` overload; namespace alias on a header's last line; late body sees one overload | `sema_overload.cpp`, `parse_decls.cpp`, `parser_impl.h` | one file each |
| #121 and #147, #122 | concepts named like `std` templates; `__PRETTY_FUNCTION__` without member names | `sema_templates.cpp:concept_id_at`, `type_display.cpp` | `issue-121.patch`, `issue-122.patch`. Tested on glaze files (section 6), not on the issues' own examples |

### Memory and time, not correctness
| Issue | Note |
|---|---|
| #203 | clean-up code inside `requires`. Needed in practice for two glaze files (section 6) |
| #152 | the example still shows the fault on stock; Widgets does not need the fix (same program, similar time) |
| #139, #151, freeing `requires` nodes, freeing the parser | together with #152 and #203: Widgets peak 6.45 GB with "fixed", 8.15 GB with six fixes (one run each, machine shared). Not split here |

### No longer needed, or no evidence that it is
| Part | Evidence on 0.4.28 |
|---|---|
| #185, #186 | their examples pass on stock and on "fixed" without our change: upstream fixed them in 0.4.26 |
| #123, #124, #157 | the examples pass on stock and with our whole function-pointer group removed |
| #112, #167, #170, #187 | examples pass on stock; our change was already dropped for 0.4.26 |
| `first_arg_is_member_value` (`parse_decls.cpp`), `initializer_list` in the `lazy_args` list (`sema_templates.cpp`) | no filed issue; nothing we ran needs them. **Not checked:** the full application |

## 3. A regression in our correctness patch

**The #190 part of our patch makes "fixed" reject valid programs that stock 0.4.28 compiles.** The error is
`no matching function for call to '...'`, for a function template that the file does see. Measured; there is no sign of it in stock.

| Compiler | Reproducer ([`../reproducers/extra/fixes-regression`](../reproducers/extra/fixes-regression)) | Generated valid programs rejected | #190's own example |
|---|---|---:|---|
| g++, stock 0.4.28 | prints 1 | 0 of 7000 | g++ correct, stock wrong |
| "fixed" | rejected | 346 of 7000 | correct |
| stock + the original #190 part only | rejected | 58 of 1000 | correct |
| "fixed" without the #190 part | prints 1 | 0 of 1000 | wrong |
| the six-fix patch | prints 1 | 0 of 1000 | wrong (not included) |
| **"fixed" + the correction** | prints 1 | **0 of 7000** | correct |
| **stock + the corrected #190 patch** | prints 1 | 0 of 2000 | correct |

No compiler built a program that ran and printed something wrong. The generator (`scripts/fuzz_templates.py`, seeds 1 to 4) writes 2 or 3
source files and 3 to 6 headers that include each other in random order; its rate says nothing about how often real code is hit.
We ran the reproducer with 30 compilers that each lack one part and 20 that each have only one part: leaving out #190 is the only
omission that removes the error, and #190 is the only part that causes it alone
(`scripts/regress.sh`).

**Cause.** ftlc stores each read of a header and reuses it in later files (`preprocess.cpp:shared_include`, `share_read`). If a header
is entered when its include guard is already defined, and the guard does not cover the whole file (here `#if 0` / `#endif` comes first),
that entry is stored as a read too, although it contains no declarations. A later file that does not have the guard defined can be
given this empty read. The list of reads for that file (`unit_exact_reads`) then lacks the read that declared the template. Our #190
part uses that list to decide which templates a file can see, so it hides a template that is visible. #386 describes the same stored empty
read, there with lost macros. With the change proposed in #386, 3 of the first 1000 programs still fail, so that alone is not enough.

**Correction.** `patches/issue-190-correction.patch` (+12 -1 lines, on top of "fixed"): a file that takes over such an empty read, directly
or inside another read, is marked as having an incomplete list, and the template check is then not used for that file. In such a file
#190 can still happen, as on stock. `patches/issue-190.patch` is the whole corrected part for stock 0.4.28 (+24 -5);
`patches/issue-190-original-has-regression.patch` is the old one.

What was run on "fixed" + correction, and on "fixed" without the #190 part:

| Check | With the correction | Without the #190 part |
|---|---|---|
| all issue examples, compared with "fixed" | no difference | only #190's example fails |
| 19 QtCore tests against g++ | 19 of 19 the same | 19 of 19 the same |
| Widgets program | byte-identical to the one from "fixed" | byte-identical to the one from "fixed" |

Not checked: ftlc's own tests. The whole application has been checked since, in [`../final/`](../final/README.md). All our earlier measurements with "fixed" used the patch with the regression. For the
Widgets program it made no difference to the output file.
Raw: `raw/regression-fuzz.txt`, `raw/regression-fuzz-corrected.txt`, `raw/regression-matrix.txt`, `raw/regression-core19-*.txt`, `raw/regression-widgets.txt`.

## 4. Bugs that compile silently, still open on 0.4.28

All were rerun on stock 0.4.28 and still give the wrong result (measured, `raw/issues-stock-fixed-gcc.txt`, `raw/unfiled-single-file.txt`).
"Seen in" comes from our notes except where marked.

| Issue | Effect | Seen in |
|---|---|---|
| **#211** | object size of an incomplete type is used in a destructor | **measured: Widgets program crashes at start** |
| #216 | the call does nothing | `QVariantAnimation`, crash in `QMainWindow`; we now avoid the cast in Qt |
| #168 | wrong overload in the second file | QXlsx (there as a compile error) |
| #169 | first byte of a base class cleared in constexpr and global objects | glaze writes JSON values to a wrong place |
| #190 | wrong function template in the second file | `QT_USE_QSTRINGBUILDER` |
| #88 | constraint through a member alias template ignored | `QThreadPool`; Qt changed to avoid it |
| #386, #388, #389, #390 | macros missing or wrong in a second file, from the stored header reads | #389 or #390: one pair of Widgets files in one order, there as a compile error. **Not in our patch**; no effect on our programs known, not searched for |
| #404, #405, #406 | `std::hash` specialization, globals and unnamed namespaces mixed up between files | several Qt files joined into one. Not in our patch |
| not filed: `pthread_clockjoin_np` / `pthread_timedjoin_np` with a null timeout | crash | `QThread::wait`; Qt changed to avoid it |
| not filed: `clone()` with `CLONE_VM` and `CLONE_VFORK`, or `CLONE_PIDFD` | `EINVAL` without a system call | `QProcess`; Qt changed to avoid it |

## 5. What we change on the Qt side

Qt still builds with g++: most changes are inside `#ifdef __FTLC__`. Sizes are from the working tree, `raw/qtbase-working-tree.patch`
(`scripts/qtcats.py`). It is a change to Qt's source and falls under Qt's licences, not under ftlc's.

| Kind | Files | Lines |
|---|---:|---|
| Other source changes, nearly all to avoid an ftlc bug | 78 | +379 -122 |
| Renames or names things that clash between files (62 of the added lines name HarfBuzz's unnamed structs) | 9 | +104 -101 |
| One program: a class or macro must be the same in every file | 21 | +81 -15 |
| Missing instructions and intrinsics (`vldmxcsr`, `_mm256_maskz_cvtps_ph`, ...) | 2 | +17 -1 |
| PCRE2's JIT off | 1 | +4 |
| Library identity macros (`__GLIBCXX__`) | 2 | +3 -1 |

Outside Qt's sources:
- Force-included headers, 333 lines: names missing from the Linux headers (#51 and unfiled ones), renamed `*_ordering` classes, and cancelled `QT_NO_*` macros so that classes are the same in all files.
- One line in an OpenSSL header (#130).
- Build options: static build; one command from source instead of archives; 144 files precompiled because their options differ.

**Genuine differences, not bugs:** static programs only; an `.o` is not machine code, so all files form one program and Qt's per-module
class variations clash; no JIT code; ftlc is neither libstdc++ nor libc++.

### Which QtCore changes does 0.4.28 still need? (measured)
Each QtCore change was taken back alone in a private copy of Qt, and one QtCore test was built with "fixed" and run
(`scripts/qtrevert.py`, `raw/qt-changes-core-one-by-one.txt`). These still fail:

| Qt files | ftlc bug | Issue |
|---|---|---|
| `qrandomaccessasyncfile_threadpool.cpp`, `qbytearray.cpp`, `quuid.cpp` | inherited `initializer_list` constructor template | not filed, repro 16 |
| `qurlquery.h`, `qjsondocument.h`, `qjsonvalue.h` | inline move constructor defined outside the class, two files | not filed, repro 23 |
| `qfloat16.h`, `qchar.h`, `qstring.h` | template friend hides a non-template friend | #48 |
| `qcborstreamreader.cpp`, `qstringconverter.cpp` | type nested in a base not found through the derived class | not filed, repro 29 |
| `qshareddata.h` | declared destructor specialization, two files | not filed, repro 30 |
| `qendian.h`, `qstring.cpp` | `f<sizeof(T)>` with a type-parameter overload | not filed, repro 27 (the message here differs from the repro's) |
| `q23type_traits.h` | `std::is_scoped_enum` as a base class | not filed, repro 18 |
| `qhash.h` | member with the same name as its type | not filed, repro 20 |
| `qfutureinterface.h` | `reverse_iterator` over `void` instantiated early | not filed, repro 21 |
| `qstringlistmodel.cpp` | `M{{p, p}}` for a map | #113, still open for maps: `std::map<int, int> m{{p1, p2}}` fails on stock |
| `q20algorithm.h` | `using std::ranges::X;` in a namespace | #114 (tracked in #91) |
| `qspan.h` | protected member alias template | #54 |
| `qvarlengtharray.h` | `sizeof` of a member named `array` | #47 (tracked in #91) |
| `qfuture.h` | nested class instantiated with its enclosing template | #53 (tracked in #92) |
| `qvariantanimation_p.h` | two `enable_if` overloads ambiguous | not filed, no small reproducer |
| `qstringview.h` | `inline` only on the first declaration: multiple definition | not filed; two small attempts did not reproduce it |
| `qfloat16.cpp`, `qnumeric_p.h` | missing intrinsics and `vldmxcsr` | not filed |
| `q20chrono.h`, `qmetaobject*`, `qsocketnotifier.h` and its users, `mimetypes/` | not ftlc bugs | genuine differences |

29 other QtCore changes can each be taken back alone: the test still builds and matches g++. They **cannot all go together**:
- All 29, QtCore test: 1 error, `qeasingcurve.cpp:1471 call to 'qBound' is ambiguous`. `qeasingcurve.cpp` and `qttypetraits.h` guard against the same unfiled bug (repro 22).
- 28, without `qeasingcurve.cpp`, Widgets program: 1 error, `qflags.h:112 'Int' is a protected member of 'QFlagsStorage<...>'` (not filed, repro 43).
- 27, without `qflags.h` as well, Widgets program: 10 errors: 6 `no matching function for call to 'ceil<milliseconds>'` (`qtestsupport_core.h`),
  2 `expected ';' but found '.'` (`qset.h:295`), 1 `qBound` ambiguous, 1 `EdgeData` `operator+` (`qttypetraits.h`). So the Widgets program needs more of
  them than the QtCore test does; we did not search for the largest set that can go.

"Can be taken back" was tested with one QtCore program, so changes for silent bugs (`qthread_unix.cpp`, `qthreadpool.h`, `qvariantanimation.h`)
must stay whatever this test says.

### Which QtGui, QtWidgets and HarfBuzz changes? (measured in groups only, `raw/qt-changes-widgets-groups2.txt`)
Every group we took back fails with "fixed", so none is shown to be unnecessary. We did not take these back one by one.

| Group taken back | Errors | Kind |
|---|---:|---|
| 12 QtGui and QtWidgets changes (18 files) | 40 | Most are Qt's `removed_api.cpp` files and equal names in different files, which clash in one program (genuine difference). Compile errors that may be ftlc bugs: `qcommonstyle.cpp:674` (`?:` with `bool` and `QFlags`), `qwidget.cpp:12965` (`QSpan` constructor), `qsimpledrag.cpp:183` (`operator<<` ambiguous) |
| names for HarfBuzz's unnamed structs (5 files) | 13 | `hb-map.hh`: `cannot convert 'HB_AUTO_RETURN'`; not filed as far as our notes show |
| two other HarfBuzz changes (2 files) | 1 | `hb-ot-shaper-thai.cc:196`: a name clashes with a macro |

## 6. Shortest path

1. **One QtCore test:** #183. Measured.
2. **The Widgets program:** #183, #119, #116, #116 second case, #125 (compile errors, any order), then #211 (crash). Measured; each one is necessary and together they are enough for this program.
   One test program that prints one line is a weak check of correctness. Memory: 8.15 GB peak.
3. **The application.** We did not build it with a reduced patch. We compiled its own files and libraries (196 files, no Qt sources) one by one with `-c`:

| Compiler | Files that fail | Cause |
|---|---|---|
| stock | 17 of 196 | 12 use glaze (#121/#147 and #122; each alone is not enough), 5 are QtNetworkAuth (#184) |
| six fixes + #121/#147, #122, #184 | 2 of 196 | both read or write large JSON types with glaze: "token stream capacity exceeded" (#202) |
| the same + #202 | 2 of 196 | both hit an 8 GB memory cap |
| the same + #202 and #203 | 0 of 196 (the two files rerun; the other 194 passed without these) | largest peak 2966 MB |

   The same 196 files **in one command** (`scripts/appjoint.py`, `raw/app-joint*.txt`). It cannot link because Qt is missing; only compile errors count:

| Compiler | Compile errors |
|---|---|
| stock | 11: 10 in glaze, 1 `operator==` with a `unique_ptr` (`modsfilterform.cpp:515`) |
| six + #121/#147, #122, #184 | 1: the `unique_ptr` line |
| the same + #188 | none seen, but the run hit the 8 GB cap |
| the same + #188, #202, #203 | **0**; only Qt's functions are missing, as with "fixed" (peak 4.65 GB, "fixed" 3.01 GB) |

   So the application's own files compile with these **12 fixes** (we did not test whether all of the first six are needed for them). Whether Qt's sources for the application (network, SQL, TLS and others) need more was not tested.

   From notes, **not tested here** (they need the whole application, TLS, or its test programs):
   - #138: OpenSSL headers in C and C++ files, blocked HTTPS.
   - #168: QXlsx. #190: string builder files. Neither caused a compile error in the joint run above; they can also give wrong code without a message.
   - #212 and #214: only the application's tests. #213: now avoided in `qmutex.cpp`.
   - #169: glaze, wrong output without a message.
   - Memory: 18.4 GB with our memory fixes. Without #139, #151, #152 and #203 it would not fit in our 30 GB machine (inferred, not tried).

So the inferred order for the application is: the six, #121/#147 with #122, #184, #188, #202, #203 (measured for its own files), then #168, #169, #190, #138, then the memory issues.

## What we would do next
- Use the correctness patch only with the corrected #190 part: [`../final/patches/baseline-0.4.28.patch`](../final/patches/) has it.
- File the unfiled bugs in section 5. Repros 16, 23, 27, 29 and 30 cover most of the Qt files that still need changes.
- Test the six-fix patch on ftlc's own tests.

## Files
`patches/` (one per issue, plus the six together), `scripts/`, `raw/` (all outputs). Reproducers named by number ("repro 16", `51-...`) are in `repros/`; the examples of filed issues are in the issues themselves. `<qt>` in raw logs stands for our working folder; `work/` (compiler builds) is not published.
