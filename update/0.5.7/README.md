# The same builds with ftlc 0.5.7

Measured on 2026-12-30, the day 0.5.7 came out (15:24 UTC), on the machine and with the commands of the [original report](../../history/0.4.28.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The 0.5.6 rows were run again in the same session. The earlier releases are in [`../0.5.6/`](../0.5.6/README.md), [`../0.5.5/`](../0.5.5/README.md) and [`../0.5.0/`](../0.5.0/README.md).

**From this release on, the kit and the patches are for 0.5.7 only.** The 0.5.6 patches are in the tag
[`with-0.5.6`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.6/kit/patches) and are not maintained.

## In short

- **0.5.7 is the largest step towards building Qt as released that we have measured.** It reworks how the files of one command are kept apart, and with that the released compiler goes from 402 errors on the Widgets program to 3 (0.4.28: 283, 0.5.0: 403, 0.5.5: 459).
- **It needs two fixes to build the Widgets program** (0.5.6: four, 0.4.28: six), and both are for faults that are new for Qt in this release: #1670 and #1671. The whole application needs a third, #1672. The four fixes of 0.5.6 are no longer needed for the Widgets program.
- **It has the one-line change of #1089, so the baseline is fast again.** Widgets program: 58.1 / 57.2 s (0.5.6: 90.1 / 93.3 s). Whole application: 115.3 / 117.9 s and 14.4 GiB (0.5.6: 220.5 / 223.0 s and 15.2 GiB).
- **It repairs the examples of 17 of our issues**, among them #1082, #1083, #1120, #1179, #885, #958, #214, #386, #406 and #865.
- **Everything on is slower than on 0.5.6**: Widgets 19.3 / 20.0 s and 5.0 GiB (0.5.6: 14.3 / 14.8 s and 3.8 GiB), application 50.5 / 52.8 s and 10.7 GiB (0.5.6: 43.5 / 42.0 s and 9.7 GiB). The time is lost in our change, not in the release: 0.5.7 gives every file its own unnamed namespace for a header, so our switch that reads a header once for all files can no longer share a header that has one. The larger peak is not explained. [More below](#why-everything-on-is-slower-than-on-056).
- **Two more new faults were found without Qt.** #1673: a using-declaration for a function of an unnamed namespace makes the call ambiguous in the second file (from a generator). #1683: vector iterator types spread over many files cost time with the square of their number, 10 s for 8,000 types in 400 files where 0.5.6 took 1.8 s and 0.5.5 0.02 s (from the program of #675). The Qt builds show neither.
- **All checks pass with the 0.5.7 baseline and with everything on:** the Widgets program, 19 QtCore tests, the application's 189 test programs (3,424 checks), and the start without network.
- **The port was a large one.** 122 files of the release differ from 0.5.6, with about 5,500 changed lines in `src`. The baseline merge left 9 conflicts and the speed changes 18 (0.5.6: two each). The patches are +52 -6 lines for the two fixes, +494 -74 for the baseline and +1,620 -130 for everything on top.
- **0.5.8 came out while this was written** (18:48 UTC). A quick re-check is [at the end](#058); nothing here was ported to it.
- **We found a fault in our own speed changes while porting** (delayed function bodies, `FTLC_LAZYALL`; on 0.5.6 too) and repaired the case we found. [Its known limits](#known-limits) are listed below.

## What 0.5.7 changed in our issues

Every issue text's example was run with the released 0.5.6 and 0.5.7 binaries ([`older-issue-texts-0.5.6-0.5.7.txt`](older-issue-texts-0.5.6-0.5.7.txt): 116 the same, 16 changed, 15 of them from wrong to right and one in part), and the re-check script ran the issues and reproducers of this repository ([`RECHECK-0.5.6-to-0.5.7.md`](RECHECK-0.5.6-to-0.5.7.md)).
"Fixed" below means: the example of the issue text now gives what GCC gives. We did not try variations, except where a row says so.

| What | Result on 0.5.7 |
|---|---|
| #1082 (`redefinition of 'name'`: enumerator and struct, with a C file) | fixed |
| #1083 (`no matching function for call to 'f(int)'`, two files) | fixed |
| #1120 (`E{}` for an empty member clears a byte) | fixed |
| #1179 (hidden friend not found when the header has a `static` function of the same name) | fixed |
| #885 (a `static` variable of a header shared between two files) | fixed |
| #958 (`using namespace Q::L;` for an inline namespace) | fixed |
| #214 (only the first `static` overload of a header seen, with a C file) | fixed |
| #116, the operator case of our comment there | fixed |
| #386 (macros of a header missing in the second file), both examples | fixed |
| #389, the example of our correction there | fixed |
| #406 (the unnamed namespaces of two headers are one) | fixed |
| #88 (constraint through a member alias template ignored) | fixed |
| #54 (protected member alias template rejected) | fixed |
| #152 (the link runs twice) | its example prints what the issue expects; not looked into |
| #130 and #168 (both closed as tracked elsewhere) | their examples pass now. The larger form of #168 that Qt has still fails: [`../0.5.5/regressions/lookup-before-declaration/`](../0.5.5/regressions/) |
| #701 (feature-test macros) | partly: the example exits with 1 instead of 4, so three of its four checks pass |
| #865 (`__type_pack_element`, `std::tuple_element_t`) | fixed: 1.82 s and 956 MB on 0.5.6, 0.06 s and 56 MB on 0.5.7 |
| #866 (dispatchers updated after every file) | 0.90 s on 0.5.6, 0.22 s on 0.5.7 |
| #391, the example of our comment there | 924 MB on 0.5.6, 152 MB on 0.5.7 |
| #1089 (the loop in `read_reached`; not our issue, we had commented with Qt numbers) | fixed, with the change proposed there, which is the line our patches had. Still open on GitHub |
| #1661 (comparing vector iterators) | fixed for one file: its example with 16,000 types takes 0.78 s, and 1.20 s in a second run with other jobs on the machine (0.5.6: 11.45 s, 0.5.5: 0.04 s); the square is gone. Its `std::list` form is unchanged (4,000 list types: 10.1 s). With the types spread over many files it is worse than on 0.5.6, for another reason: #1683 below |
| #675 (rebuild with `--cache`) | **slower again**: cold 6.0 s on 0.5.6, 14.6 s on 0.5.7; after an edit the rebuild still takes about as long as the cold build. The added time is #1683 |
| #1660 (`C::const_iterator{}` through an alias), #1184 (crash), and the examples of the closed #184 and #188 | unchanged: still fail. Our baseline repairs them |
| #868, #393, #132, #493, #863, #864, #867, #869 | unchanged: same times and memory |
| the two examples in [`../0.5.5/regressions/`](../0.5.5/regressions/) that were never filed (`lookup-before-declaration`, `template-sees-other-files-function`) | unchanged: still fail. Our baseline repairs them |

The release also has, in its own form, three of our speed changes: the cases of a virtual-call dispatcher are kept between files (our `FTLC_X_ARMS`), the dispatcher for casted function types is built with the last file (our `FTLC_LATE_WIDE`), and the #1089 line. Those switches are gone from our patch.

## What the Widgets program needs on 0.5.7

Released 0.5.7 reports 3 errors in the one command (664 C++ files, 144 objects), all in QtCore:

```
qlocale_p.h: error: use of undeclared identifier 'convertDoubleTo'
qmetaobject.cpp: error: no matching function for call to 'find_if_not(const char*, const char*, bool(char))'
qmetaobject.cpp: error: no matching function for call to 'find_if_not(std::reverse_iterator<const char*>, std::reverse_iterator<const char*>, bool(char))'
```

`kit/patches/widgets-fixes-0.5.7.patch` (two parts, +52 -6 lines) makes it build and print its two lines.
Errors when one part is left out, one build each ([`raw/checks/two-out.txt`](raw/checks/two-out.txt)); the parts are in [`patches/`](patches/):

| Part | What it is | Errors without it |
|---|---|---|
| `member-body-own-copy.patch` (+42 -2 lines) | #1670: a member function body of a header cannot call a function of an unnamed namespace of another header, in the second file | 1 |
| `static-of-header-as-argument.patch` (+10 -4 lines) | #1671: a `static` function of a header cannot be passed to a template by name, in the second file | 2 |

The whole application needs a third part, which is in the baseline: `template-declared-again.patch` (+18 lines) for #1672. With the two parts above it stops at `qbytearray.h: error: redefinition of 'erase'`.
With all three it still stops at three errors (two `static_assert`s in glaze's `type_support.hpp`, and `invalid operands 'std::unique_ptr<...>' and '...' to binary 'operator=='` in a file of the application), which older parts of the baseline repair (#188 is the second one).

## New in 0.5.7

0.5.7 keeps the files of one command apart in a new way: a header that holds per-file state (a `static` function or variable, an unnamed namespace) gives each file its own copy of that state, and a lookup filters by file.
That repairs most of the "two files" issues above. The first four faults below are places where one path does not filter yet; the fifth is a cost. Each is filed with a small example, and four with a change; the examples and changes are in [`regressions/`](regressions/).

### #1670: a member body cannot call a function of an unnamed namespace from another header

```cpp
// n.h
#pragma once
namespace {
int twice(int v) { return v + v; }
}
// h.h
#pragma once
#include "n.h"
struct S {
    static int four() { return twice(2); }   // 0.5.7, second file: use of undeclared identifier '(anonymous2)::twice'
};
// a.cpp
#include "h.h"
// b.cpp
#include "h.h"
int main() { return S::four(); }
```

- `ftlc a.cpp b.cpp`: 0.5.5, 0.5.6 and GCC build it and it exits with 4.
- **Where Qt meets it:** a member function in `qlocale_p.h` calls `convertDoubleTo`, which `qnumeric_p.h` defines in an unnamed namespace. `qlocale_tools.cpp` and `qstring.cpp` in one command are enough.
- **Cause:** the body of `S::four` is analysed once, with the first file's text. For the second file the compiler asks whether `twice` was declared before the body, and the second file's own `twice` has a later number than the first file's body.
- **The change:** `member-body-own-copy.patch`, 44 lines. It records where a file defines a class again, and lets a member body of an earlier file see what this file declared before its own copy of the class.
- **Checked with 16 variations** in which the order of declarations differs between the files ([`scripts/cases.sh`](scripts/cases.sh), [`raw/checks/cases-final.txt`](raw/checks/cases-final.txt)): released 0.5.7 gives what GCC gives for 6, the baseline for 15. The one left is a better overload that the second file declares after the class: GCC builds it, the baseline reports `no matching function`.

### #1671: a `static` function of a header cannot be passed to a template by name

```cpp
// h.h
#pragma once
namespace { }
static inline bool is_space(char s) { return s == 32; }
// a.cpp
#include "h.h"
// b.cpp
#include "h.h"
template <class P> int g(P p) { return p(32); }
int main() { return g(is_space); }   // no matching function for call to 'g(bool(char))'
```

- The small example fails on 0.5.5 and 0.5.6 too. Qt's own files build with 0.5.6 and fail with 0.5.7; we did not find out what lets 0.5.6 get past it there.
- **Where Qt meets it:** `qmetaobject.cpp` has `std::find_if_not(in.begin(), in.end(), is_space)` with a `static` function of a private header. `qchronotimer.cpp` and `qmetaobject.cpp` in one command are enough.
- **Cause:** the function has one copy for each file that reads the header, and the copies stay in one overload list. A call filters the list by file; the code that turns a function name into a value for template deduction does not, so it sees two overloads of one type and deduces nothing.
- **The change:** `static-of-header-as-argument.patch`, 14 lines: the same filter in those two places.

### #1672: a function template named like a library one is a `redefinition` in the second file

```cpp
// h.h
#pragma once
struct B {};
namespace { }
template <typename T> int erase(B&, const T&) { return 1; }   // 0.5.7, second file: redefinition of 'erase'
// a.cpp
#include "h.h"
// b.cpp
#include "h.h"
int main() { B b; return erase(b, 1); }
```

- 0.5.5, 0.5.6 and GCC build it. No library header is needed.
- The names we tried: `erase`, `swap`, `get`, `begin`, `size`, `move`, `min`, `data`, `apply` and `make_pair` fail; `sort`, `find`, `to_string`, `visit` and a name of our own build.
- **Where Qt meets it:** `qbytearray.h` and `qstring.h` each have `template <typename T> qsizetype erase(...)`. A file that includes `<QtCore/qstring.h>` followed by one that includes `<QtCore/qbytearray.h>` is enough. The Widgets program does not show it; the application does.
- **Cause:** the first file's templates are hidden from the second file until it declares them itself. At that declaration the lookup then finds the library's template of the same name, takes the program's template for a new one beside it, and meets the first file's entry.
- **The change:** `template-declared-again.patch`, 18 lines: when the lookup gave a library template, look for a hidden entry of the program with the same text and go on with that one. A first version without the same-text test made one of 1,475 generated programs fail that released 0.5.7 builds.

### #1673: a using-declaration for a function of an unnamed namespace is ambiguous

```cpp
// h.h
#pragma once
namespace N { namespace { int s1() { return 3; } } }
using N::s1;
// a.cpp
#include "h.h"
int fa() { return s1(); }
// b.cpp
#include "h.h"
int fa();
int main() { return s1() + fa(); }   // 0.5.7: call to 'N::(anonymous3)::s1' is ambiguous
```

- 0.5.5, 0.5.6 and GCC build it and it exits with 6. The two candidates in the message are the copies of the two files.
- **Not met in Qt.** Found by `fuzz_static.py`, the generator of programs with per-file state in headers: of its 887 valid programs released 0.5.7 rejects 118, 117 of them with this message (the three we looked at have this shape). The same generator shows what the release gained: 0.5.6 built 99 of the 887 with a wrong result, 0.5.7 builds 3.
- No change tried.

### #1683: vector iterator types in many files are quadratic

[`regressions/vector-iterators-many-files/`](regressions/vector-iterators-many-files/): `gen.py` writes files that each have their own element types, and for each type a function with `v.begin() == v.end()`. The `parse + sema` line of `ftlc --time -w p/*.cpp -o p/app`, best of 3, one core, in seconds:

| 8,000 vector types in | 0.5.5 | 0.5.6 | 0.5.7 | 0.5.7 with the change |
|---|---|---|---|---|
| 1 file | 0.02 | 1.79 | 0.32 | 0.32 |
| 100 files of 80 | 0.02 | 1.70 | 10.33 | 0.49 |
| 400 files of 20 | 0.02 | 1.81 | 10.04 | 0.81 |
| 8,000 files of 1 | 0.02 | 1.85 | 10.39 | 9.20 |
| 16,000 types in 800 files of 20 | 0.04 | 8.90 | 56.68 | 4.08 |

- **In one file 0.5.7 repairs #1661.** Across files the time grows with the square of the number of types on 0.5.6 and 0.5.7, and 0.5.7 takes five to six times as long.
- **Cause:** every vector iterator type declares plain `operator+` friends in the one overload chain of that name, one in 0.5.6 and three in 0.5.7. `Parser::declare_func_impl` has an index so that it need not walk the chain (the repair of #93), but the index is cleared at the end of every file and only built again when the chain's length is a power of two. Until then each declaration is compared with the whole chain. A counter gave about 290 million steps for the 400 files on 0.5.7, about 30 million on 0.5.6, and 528 with all types in one file.
- **How we met it:** the program of #675 again (400 files, 20 classes each that fill and sort a `std::vector` of themselves): analysis 0.84 s on 0.5.5, 4.15 s on 0.5.6, 12.6 s on 0.5.7 ([`raw/checks/675-phases.txt`](raw/checks/675-phases.txt)).
- **A change that helps but is not a repair:** `fix.patch` there (+5 -1 lines) builds the index again at the first declaration after a file ended. It still walks each chain once per file, as the row with 8,000 files shows. With it the program of #675 is analysed in 2.4 s. It is not in our patches.
- **Qt does not show it**: the Qt builds have few vector types.

## Measurements

One session, rows in turn, two rounds (`first / second`). Raw outputs: [`raw/`](raw/); `raw/session.txt` has the order.
**The machine was not idle this time:** another session of ours ran small compiler jobs all day, a load of 2 to 3 on 24 threads. Each row waited for enough free memory; the 0.5.6 rows were run again in the same session, so the comparison between the releases is fair, and the instruction counts do not depend on the load.

**Widgets program** (CPUs 0-7, 6 back-end threads, 12 GB cap):

| | Errors | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB |
|---|---|---|---|---|---|---|
| 0.5.7 released | 3 | 55.6 / 52.8 | stops at the errors |  |  | 6.39 / 6.40 |
| 0.5.7 with the two fixes | 0 | 60.5 / 54.5 | 26.7 / 23.3 | 29.6 / 27.2 | 3.3 / 3.2 | 6.49 / 6.50 |
| 0.5.7 baseline | 0 | 58.1 / 57.2 | 24.3 / 24.0 | 29.4 / 28.9 | 3.5 / 3.4 | 6.21 / 6.22 |
| 0.5.7 everything, switches off | 0 | 56.9 / 55.7 | 24.5 / 24.0 | 28.1 / 27.7 | 3.4 / 3.3 | 6.23 / 6.22 |
| **0.5.7 everything on** | 0 | **19.3 / 20.0** | 3.1 / 3.5 | 11.9 / 12.2 | 3.2 / 3.3 | **5.01 / 5.02** |
| 0.5.6 released | 402 | 84.0 / 82.6 | stops at the errors |  |  | 8.47 / 8.46 |
| 0.5.6 baseline | 0 | 90.1 / 93.3 | 23.9 / 22.6 | 61.9 / 66.3 | 3.4 / 3.5 | 6.53 / 6.53 |
| 0.5.6 baseline + the one-line loop fix | 0 | 58.0 / 57.3 | 22.6 / 21.6 | 31.1 / 31.4 | 3.6 / 3.5 | 6.54 / 6.54 |
| 0.5.6 everything on | 0 | 14.3 / 14.8 | 1.4 / 1.8 | 8.9 / 8.9 | 3.2 / 3.1 | 3.76 / 3.75 |

**Whole application** (993 source files, 1,153 objects; 24 CPUs, 12 back-end threads, 19,500 MB cap):

| | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| 0.5.7 baseline | 115.3 / 117.9 | 45.4 / 47.6 | 55.0 / 55.7 | 11.5 / 11.0 | 14.43 / 14.42 | 911 / 911 |
| **0.5.7 everything on** | **50.5 / 52.8** | 11.8 / 13.0 | 29.0 / 29.7 | 5.9 / 6.1 | **10.72 / 10.68** | 471 / 471 |
| 0.5.6 baseline | 220.5 / 223.0 | 40.0 / 42.7 | 166.6 / 165.3 | 10.1 / 11.5 | 15.21 / 15.19 | 2,768 / 2,768 |
| 0.5.6 baseline + the one-line loop fix | 116.2 / 113.7 | 41.2 / 40.8 | 61.1 / 58.9 | 10.2 / 10.2 | 15.21 / 15.21 | 931 / 931 |
| 0.5.6 everything on | 43.5 / 42.0 | 10.7 / 10.0 | 23.8 / 22.9 | 5.7 / 5.9 | 9.72 / 9.72 | 403 / 403 |

- "Everything, switches off" is the baseline plus the parts of the everything patch that have no switch. Its Widgets program is byte for byte the baseline's. It was not run on the application.
- The released compilers and the two-fix compiler were not run to the end on the application: they stop at errors.
- The 0.5.6 compilers are those of [`../0.5.6/`](../0.5.6/README.md), built from the tag's patches with the 0.5.6 release. "Baseline + the one-line loop fix" was the kit's `scanfix`; 0.5.7 has that line, so there is no such row for it.
- The switches are those of [`kit/README.md`](../../kit/README.md).

### Why everything on is slower than on 0.5.6

> **Correction, later the same day:** the 0.5.7 everything patch also has a fault of ours: a line of the header sharing could never run. Repaired, the Widgets
> program takes 22.7 / 24.1 s and 4.8 GiB instead of 23.6 / 24.7 s and 5.0 GiB (one session, a slower day). The explanation of the time below stands;
> a small part of the unexplained memory was this. [Details](../0.5.9/README.md#a-fault-in-our-057-patch).

- Our largest saving is `FTLC_HDRMEMO`: a header is read and analysed once, and later files that would read the same text reuse the result. On 0.5.6 the read phase of the Widgets build went from 21 s to 1.3 s with it.
- 0.5.7 gives each file its own unnamed namespace for a header: at the end of every file the unnamed namespaces it met are renamed, those of headers too. A result that holds an unnamed namespace belongs to one file now.
- With the switches as merged, the Widgets program had 629 errors (`use of undeclared identifier` for functions of unnamed namespaces in Qt's private headers). So the 0.5.7 patch **never shares a read that holds an unnamed namespace**.
- **That explains the time.** We put the same rule into the 0.5.6 everything compiler: its Widgets build then takes 18.8 s (read 3.7 s, analyse 11.0 s; one build) instead of 14.3 / 14.8 s. 0.5.7 takes 19.3 / 20.0 s.
- **It does not explain the memory.** With the rule 0.5.6 still peaks at 3.74 GiB, and 0.5.7 at 5.0 GiB. We did not look into where the 1.3 GiB go.
- Measured alone on the Widgets program, one build each: `FTLC_HDRMEMO` 27.2 s and 5.32 GiB, `FTLC_LAZYALL=3` 50.4 s, baseline 55.1 s and 6.21 GiB.
- Getting the time back would need the shared result to carry the unnamed namespace per file, the way 0.5.7 does it for `static` functions. Not tried.

## The baseline for 0.5.7

`kit/patches/baseline-0.5.7.patch`, +494 -74 lines in 18 files, against the released source.

- **Carried over by a three-way merge** (clean 0.5.6, 0.5.6 with our patch, clean 0.5.7; [`scripts/merge3.sh`](scripts/merge3.sh)): 9 conflicts in 7 files. In each we first took the release's side ([`scripts/take_upstream.py`](scripts/take_upstream.py)) and then put back by hand, in four of them, what our part still has to do there (23 changed lines): the loop of our #119 part at the end of a file, one line of our part for headers that are read again, the wait for `std::pair` (#184), and in the function-pointer dispatcher a loop that our part removes and 0.5.7 extends, of which we keep the release's extension only. The kit patch is the record of the result.
- **Added:** the three parts for #1670, #1671 and #1672.
- **Dropped:** the one line for #1082, which the release repairs in its own way.
- **We tried to drop more and did not.** 0.5.7 replaced much of what our parts for #116 and #119 do with its own per-file code, so we built a baseline without the places where the two overlap (20 of 77 changed places; [`scripts/pick.py`](scripts/pick.py)). The application built, but with 1,201 x 10^9 instructions instead of 911 (170 s instead of 113 s, one build each), and of 1,475 generated overload programs it rejected 355, as many as the release (354), where the baseline as published rejects 61. A first cut also made the two unfiled examples of the table above fail again. The parts stay.
- **Kept, not tested one by one on 0.5.7:** everything else of the 0.5.6 baseline.

## Checks

| Check | Baseline | Everything on |
|---|---|---|
| Widgets program | 0 errors, prints the two lines | the same |
| 19 QtCore tests against GCC | 19 of 19 the same | 19 of 19 the same |
| The application's 189 test programs | 189 pass, 3,424 checks | 189 pass, 3,424 checks |
| Application start without network | still running after 10 s; the picture of the first window is the same file as with the 0.5.6 baseline | the same |
| Issue texts, against released 0.5.7 | 4 changed, all from wrong to right: #1184, #1660 and the older #184, #188 | against the baseline 1 more passes (text 23) |
| Reproducers of what Qt needs | as released 0.5.7 | one more passes (23) |
| The four examples of [`../0.5.5/regressions/`](../0.5.5/regressions/) (released 0.5.7 fails two) | all pass | all pass, with the switches off and on |
| 16 file-order variations of #1670 against GCC (released 0.5.7: 6 the same) | 15 the same | 11 the same |
| 1,000 generated template programs | 0 wrong (released 0.5.7: 2 rejected; 0.5.6: 58) | 0 wrong |
| 1,000 generated `static` programs, 887 valid | 121 wrong or rejected, the same count as released 0.5.7 (118 rejected, 3 wrong results) | 111 rejected, 0 wrong results |
| 5,000 generated overload programs with a C file in some commands, 4,933 valid | rejects 203 (released 0.5.7: 1,173); none that the release builds | rejects 349, of which 125 are programs the release builds |
| 5,000 without a C file, 4,944 valid | rejects 147 (released: 1,237); **2 are programs the release builds** | rejects 348, of which 164 are programs the release builds |

- The application is only started in a sandbox without network (it reports to the project's real Sentry); nothing that needs an account was exercised.
- `kit/build_compilers.sh` with the 0.5.7 source and the patches published here builds `sixfix`, `baseline` and `everything` compilers that are byte for byte the measured ones.
- The 111 and 121 in the `static` row are nearly all #1673, which we did not repair. On 0.5.6 this row was 175 for the release and 0 for everything on; the 0 came from sharing header reads, which hid the per-file faults of that release.

## Known limits

Of our patches on 0.5.7, each measured:

- **The baseline rejects 2 of 4,944 generated valid programs that released 0.5.7 builds** (`redefinition of 'eq'`). Reduced: [`regressions/baseline-loses/`](regressions/baseline-loses/), two causes, both in older parts of the baseline (a function template and a `static` function of the same name in headers that two files read in different orders). Without those two parts the baseline rejects 603 of the 4,944 instead of 147 and loses 3 instead of 2, so they stay. On 0.5.6 the count was 1 of 4,933 in the other row.
- **Delayed function bodies (`FTLC_LAZYALL`) had a fault that our checks had missed**, on 0.5.6 too: a template body compiled late could see a function that only a later file declares, and the call became ambiguous. The four examples of `../0.5.5/regressions/` had only been run with the switches off. Repaired for a template in a source file. **Still wrong** for a template in a header that two files read: [`regressions/template-in-header-sees-other-files-function/`](regressions/template-in-header-sees-other-files-function/). With two files in the command the baseline builds it and everything on does not; with three files it is the other way round. Released 0.5.7 fails both.
- **Everything on accepts three of the 16 file-order variations that GCC rejects** (a function declared after the class in the second file). In two more its result differs from GCC's; in those the two files give the member body two meanings, which the language does not allow. With bodies compiled late, a body sees what the whole file declared.
- **Everything on rejects 125 and 164 generated overload programs that the release builds** (0.5.6: 119 and 160), and some of them end with "out of memory" under the 6 GB limit of the run: unchanged from [`../0.5.5/fix119/`](../0.5.5/fix119/README.md).

## Not done

- Released 0.5.7 and the two-fix compiler on the application, to the end.
- Each kept baseline part alone, and each switch alone (two were run once on the Widgets program, above).
- A change for #1673, a real repair for #1683, and sharing header reads that hold an unnamed namespace.
- Where the 1.3 GiB go that everything on needs more than on 0.5.6.
- The port to 0.5.8.
- Variations of the 17 examples that 0.5.7 repairs.
- A profile of the 0.5.7 baseline.
- ftlc's own tests: the release does not ship them. The patches are evidence and a starting point, not merge-ready code.

## 0.5.8

0.5.8 came out at 18:48 UTC, after the measurements above. Only the quick re-check was run with it ([`RECHECK-0.5.7-to-0.5.8.md`](RECHECK-0.5.7-to-0.5.8.md)); the patches here are for 0.5.7.

- 30 files of the release differ from 0.5.7, with about 1,100 changed lines in `src`. Its notes name loading shared libraries and more per-file state for headers (`static` variable templates, local classes in `static` functions).
- No issue example and no reproducer gives another result than on 0.5.7, also not among all the issue texts we keep (139 examples). The examples of #1670 to #1673 still fail, and #1683 takes the same time (10.5 s for the 400 files).
- **The Widgets program still stops with 3 errors on released 0.5.8,** but not the same three: the two of #1671, and `redefinition of 'erase'` (#1672), which on 0.5.7 only the application showed. The error of #1670 is not among them; its small example still fails. The released compiler gets to the errors in 45.5 s with a peak of 5.64 GiB (0.5.7 in the same check: 50.5 s and 6.42 GiB), one run each.
- Our three new fixes apply to the 0.5.8 source unchanged. `baseline-0.5.7.patch` fails in two places, so the kit does not take 0.5.8.

## Files

| Path | What |
|---|---|
| `RECHECK-0.5.6-to-0.5.7.md` | output of [`../recheck.py`](../recheck.py): issue examples, reproducers, which 0.5.6 patches still applied, the commands of #493 and #675, the released compiler on the Widgets program |
| `older-issue-texts-0.5.6-0.5.7.txt` | every issue text's example on both releases |
| `patches/` | the three new fixes, one file each. The first two are `widgets-fixes-0.5.7.patch` |
| `RECHECK-0.5.7-to-0.5.8.md` | the same script's output for 0.5.8, see [0.5.8](#058) |
| `regressions/` | small examples for #1670 to #1673 and #1683 with the changes we filed, the two programs our baseline loses, and the header-template example ([`regressions/README.md`](regressions/README.md)) |
| `scripts/` | the merges, the builds, the checks and the session as run (paths are ours: `<qt>` is our project folder). `resolve_speed.py` settles the 18 conflicts of the speed changes |
| `raw/` | outputs of the measuring session (`session.txt`, `tables.md`, `widgets/`, `app/`), of the checks (`checks/`) and of the two reductions (`port/`) |
| [`../../kit/patches/`](../../kit/patches/) | `widgets-fixes-0.5.7.patch`, `baseline-0.5.7.patch`, `everything-on-baseline-0.5.7.patch` |
