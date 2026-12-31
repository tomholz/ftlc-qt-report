# The same builds with ftlc 0.5.9

Measured on 2026-12-30, the day 0.5.9 came out (23:42 UTC), on the machine and with the commands of the [original report](../../history/0.4.28.md).
**Baseline** again means a release plus our correctness fixes, and **everything on** the baseline plus our speed and memory changes.
The 0.5.7 rows were run again in the same session. The page before this one is [`../0.5.7/`](../0.5.7/README.md); 0.5.8 had only a quick re-check there.

**From this release on, the kit and the patches are for 0.5.9 only.** The 0.5.7 patches are in the tag
[`with-0.5.7`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.7/kit/patches) and are not maintained.

## In short

- **0.5.9 itself changes nothing for these builds.** In the compiler it differs from 0.5.8 in four files: the upgrade command, its call, one runtime file for loading libraries, and the version. What follows comes from 0.5.8.
- **The Widgets program needs four fixes** (0.5.7: two): #1670, #1671, #1672 and a new one, **#1999**. The released compiler stops with 3 errors, as 0.5.7 did, but not the same three.
- **#1999 is new since 0.5.8:** an inline function whose definition does not repeat `inline` can be a `multiple definition`. Filed with two small examples and a change.
- **Everything is slower than on 0.5.7, for one reason.** Since 0.5.8 a header with a lambda or local class in a `static` function is read again for every file. Whole application: baseline 134.0 / 130.5 s and 14.8 GiB (0.5.7: 115.6 / 125.3 s and 14.4 GiB), everything on 69.1 / 69.3 s and 12.9 GiB (0.5.7: 54.0 / 55.5 s and 10.7 GiB).
- **The rule is right, and one word in Qt gives nearly all of it back.** One template in `qbytearrayalgorithms.h`, a header that nearly every file reads, is `static` for no need. Without that word everything on takes 56.2 / 55.4 s and 10.8 GiB. [More below](#one-word-in-qt).
- **All checks pass with the baseline and with everything on:** the Widgets program, 19 QtCore tests, the application's 189 test programs (3,424 checks), and the start without network.
- **We found a fault in our published 0.5.7 patch:** a line of our header sharing could never run. It cost about 1 s and 0.2 GiB there and no correctness. [Details](#a-fault-in-our-057-patch).

## What changed in our issues

Every issue text's example was run with the released 0.5.7 and 0.5.9 ([`older-issue-texts-0.5.7-0.5.9.txt`](older-issue-texts-0.5.7-0.5.9.txt)): 141 give the same result, and one changed, that of the new #1999.
The re-check script says the same for the issues and reproducers of this repository ([`RECHECK-0.5.7-to-0.5.9.md`](RECHECK-0.5.7-to-0.5.9.md)); the times it marks as changed there are of runs under two seconds.

- **Still there:** #1670, #1671, #1672, #1673, and the cost of #675 (17 s cold, and about as long after an edit), which is mostly #1683.
- **Better since 0.5.8:** the local classes and lambdas of a header's `static` functions, and its `static` variable templates, belong to each file. Of nine small programs that test this, released 0.5.7 builds five with a wrong result and 0.5.9 none ([`regressions/`](regressions/README.md#per-file-local-types)).

## #1999: an inline function is a `multiple definition`

```cpp
// decl.h
#pragma once
inline int f(int);
// h.h
#pragma once
#include "decl.h"
static int g(int x) { auto l = [x] { return x; }; return l(); }
int f(int x) { return x + 1; }          // 0.5.8 and 0.5.9, second file: multiple definition of 'f(int)'
// a.cpp
#include "h.h"
int fa() { return f(1); }
// b.cpp
#include "h.h"
int fa();
int main() { return f(2) + fa(); }
```

- `ftlc a.cpp b.cpp`: 0.5.6, 0.5.7 and GCC build it and it exits with 5.
- **Where Qt meets it:** `qbytearrayalgorithms.h` declares `inline qsizetype findByteArray(...)`, and `qbytearrayview.h` defines it without `inline`.
- **Cause:** because of the lambda in `g`, `h.h` is now read again for the second file, and `f` is defined again. Two places then decide whether that is allowed. One asks whether *this file* declared `f` inline, but `decl.h` was not read again. The other, for definitions that a later weak attribute could turn weak, only looks at the words on the definition. Qt runs into the second.
- **The change:** [`patches/inline-declared-elsewhere.patch`](patches/inline-declared-elsewhere.patch), +6 -3 lines: decide it once, for both places, and take the same header text as inline if the first file did. Without the `inline` declaration it is still an error, as with GCC.
- **Not covered:** two different headers that define the same inline function with different text. That program breaks the one-definition rule; GCC builds it, ftlc reports it.

## What the Widgets program needs

Released 0.5.9 reports 3 errors (664 C++ files, 144 objects): the two of #1671, and `redefinition of 'erase'` (#1672).
Errors when one of the four parts is left out, one build each ([`raw/checks/two-out.txt`](raw/checks/two-out.txt)); the parts are in [`patches/`](patches/):

| Part | Issue | Error without it |
|---|---|---|
| `static-of-header-as-argument.patch` | #1671 | `no matching function for call to 'find_if_not(...)'`, twice |
| `member-body-own-copy.patch` | #1670 | `use of undeclared identifier 'convertDoubleTo'` |
| `template-declared-again.patch` | #1672 | `redefinition of 'erase'` |
| `inline-declared-elsewhere.patch` | #1999 | `multiple definition of 'QtPrivate::findByteArray(...)'` |

The first three are the 0.5.7 patches, unchanged.

## Measurements

One session, rows in turn, two rounds (`first / second`). Raw outputs: [`raw/`](raw/); `raw/session.txt` has the order. A desktop session was running (load about 1.5 to 2 on 24 threads), and the machine was slower than for the 0.5.7 page,
where the same 0.5.7 compilers took 58.1 / 57.2 s and 19.3 / 20.0 s on the Widgets program. Compare only within these tables.

**Widgets program** (CPUs 0-7, 6 back-end threads, 12 GB cap):

| | Errors | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB |
|---|---|---|---|---|---|---|
| 0.5.9 released | 3 | 48.0 / 47.4 | stops at the errors |  |  | 5.58 / 5.60 |
| 0.5.9 with the four fixes | 0 | 71.0 / 63.5 | 32.2 / 28.1 | 33.6 / 31.0 | 3.5 / 3.3 | 6.98 / 6.99 |
| 0.5.9 baseline | 0 | 68.5 / 69.8 | 30.6 / 30.2 | 32.7 / 34.7 | 3.6 / 3.5 | 6.70 / 6.69 |
| 0.5.9 everything, switches off | 0 | 68.9 / 71.3 | 31.1 / 31.5 | 33.2 / 34.8 | 3.5 / 3.5 | 6.68 / 6.70 |
| **0.5.9 everything on** | 0 | **30.6 / 32.1** | 8.5 / 9.1 | 16.8 / 17.5 | 3.5 / 3.5 | **6.39 / 6.42** |
| 0.5.9 baseline, one word less in Qt | 0 | 60.5 / 60.4 | 26.2 / 25.7 | 29.7 / 30.0 | 3.5 / 3.5 | 6.21 / 6.23 |
| **0.5.9 everything on, one word less in Qt** | 0 | **23.2 / 23.9** | 4.7 / 5.4 | 13.5 / 13.4 | 3.5 / 3.4 | **4.84 / 4.86** |
| 0.5.7 baseline | 0 | 63.0 / 65.4 | 27.5 / 28.7 | 30.4 / 31.8 | 3.6 / 3.6 | 6.17 / 6.22 |
| 0.5.7 everything on, as published | 0 | 23.6 / 24.7 | 5.4 / 5.9 | 13.0 / 13.6 | 3.5 / 3.6 | 5.01 / 5.00 |
| 0.5.7 everything on, our fault repaired | 0 | 22.7 / 24.1 | 5.0 / 4.9 | 12.9 / 14.2 | 3.4 / 3.4 | 4.83 / 4.82 |
| 0.5.9 everything on, with that fault | 0 | 33.8 / 34.7 | 9.7 / 10.4 | 18.5 / 18.9 | 3.4 / 3.5 | 7.08 / 7.08 |

**Whole application** (993 source files, 1,153 objects; 24 CPUs, 12 back-end threads, 16,000 MB cap):

| | Wall, s | Read, s | Analyse, s | Back end, s | Peak, GiB | 10^9 instructions |
|---|---|---|---|---|---|---|
| 0.5.9 baseline | 134.0 / 130.5 | 54.5 / 52.8 | 64.8 / 61.8 | 10.9 / 11.5 | 14.82 / 14.83 | 980 / 980 |
| **0.5.9 everything on** | **69.1 / 69.3** | 17.7 / 18.1 | 40.3 / 40.5 | 6.2 / 6.1 | **12.95 / 12.95** | 559 / 559 |
| **0.5.9 everything on, one word less in Qt** | **56.2 / 55.4** | 14.6 / 14.1 | 31.2 / 29.9 | 6.2 / 6.4 | **10.76 / 10.80** | 493 / 493 |
| 0.5.7 baseline | 115.6 / 125.3 | 42.5 / 51.5 | 58.0 / 58.1 | 11.3 / 11.3 | 14.41 / 14.43 | 911 / 911 |
| 0.5.7 everything on, as published | 54.0 / 55.5 | 13.2 / 14.1 | 30.5 / 31.0 | 6.2 / 6.3 | 10.69 / 10.69 | 471 / 471 |

- "Everything, switches off" builds a Widgets program that is byte for byte the baseline's.
- The application row with one word less in Qt was run right after the session, with two more runs of everything on beside it: 72.0 / 65.0 s (`raw/app/e59.x*.txt`, [`scripts/qt-row.sh`](scripts/qt-row.sh)). In `session.txt` that row stops after 0.1 s: ftlc refuses a header that differs from the one the precompiled objects were made with. The changed header was then put in a folder of its own, first in the include path, so those objects still have the original.
- The memory cap was 19,500 MB for the 0.5.7 page; the machine had less free memory this time. No row came near it.

## One word in Qt

`qbytearrayalgorithms.h`, line 81, in `namespace QtPrivate`:

```cpp
template <typename T, typename ByteArrayView, typename = std::enable_if_t<...>>
static inline T toIntegral(ByteArrayView data, bool *ok, int base)
{
    const auto val = [&] { ... }();
```

- Since 0.5.8 each file needs its own copy of a `static` function's local classes and lambdas, so ftlc reads such a header again for every file. That is what the language asks for: ignoring it gave wrong results in small programs (next section).
- In the Widgets build the rule applies to few headers: nine of HarfBuzz (some reached by several paths) and four of Qt. The list also has source files, for which it changes nothing ([`raw/port/rule-headers.txt`](raw/port/rule-headers.txt)). Most are read by few files. This one is included by `qbytearray.h`, `qbytearrayview.h` and `qstringalgorithms.h`, so nearly every file reads it.
- **A template does not need `static` to be defined in a header.** With `inline T toIntegral(...)` the header has nothing per file, and the time and memory go back to those of 0.5.7: Widgets 23.2 / 23.9 s instead of 30.6 / 32.1 s, application 56.2 / 55.4 s instead of 69.1 / 69.3 s.
- The application's 189 test programs pass with the change (3,424 checks).
- It is not in the kit's Qt patch, so that the rows stay comparable with those of earlier releases. It would be a harmless change for Qt too; we have not proposed it there.
- A compiler could also avoid the cost: if a header's text expands to the same tokens, only the functions with local types need a new copy, not the whole header. Not tried.

## The port

`kit/patches/baseline-0.5.9.patch` is +500 -77 lines in 18 files, `everything-on-baseline-0.5.9.patch` +1,625 -131 on top, `widgets-fixes-0.5.9.patch` +76 -9.

- **Baseline:** the three-way merge (clean 0.5.7, 0.5.7 with our patch, clean 0.5.9) had no conflicts. Added: the part for #1999. Nothing was dropped, and the parts were not tested one by one again.
- **Speed and memory changes:** one conflict, in the function that decides whether a header has per-file state.
- **A shortcut we tried and dropped.** Our header sharing only reuses a read whose text expands to the same tokens, so we first let it ignore the new rule. The Widgets program built in 23.7 s and printed its two lines. But three of seven small programs written for the purpose gave wrong results, for example a counter per local class (`static int n` in `counter<Tag>()`) that two files then shared ([`raw/port/loose-rule.txt`](raw/port/loose-rule.txt)). Everything on follows the release's rule.
- **Repaired in our delayed function bodies (`FTLC_LAZYALL`):** with two files that each have a `static` variable template of one name, a body of the first file compiled late did not find it (`use of undeclared identifier`). Such templates had been put in one list as if they were overloads. This only shows since 0.5.8, which made them per file.

### A fault in our 0.5.7 patch

`everything-on-baseline-0.5.7.patch` has a line that notes the word `inline` in a declaration. In the merge it ended up behind a branch of the release that takes the same case first, so it never ran, and our header sharing refused some headers that it could share.
No result was wrong. Repaired, 0.5.7's Widgets program takes 22.7 / 24.1 s and 4.8 GiB instead of 23.6 / 24.7 s and 5.0 GiB. So it explains a small part of the memory that [the 0.5.7 page](../0.5.7/README.md#why-everything-on-is-slower-than-on-056) calls unexplained, and what that page says about the time stands.
On 0.5.9 the same fault would cost 3 s and 0.7 GiB. The tag's patch is unchanged.

## Checks

| Check | Baseline | Everything on |
|---|---|---|
| Widgets program | 0 errors, prints the two lines | the same |
| 19 QtCore tests against GCC | 19 of 19 the same | 19 of 19 the same |
| The application's 189 test programs | 189 pass, 3,424 checks | 189 pass, 3,424 checks; also with one word less in Qt |
| Application start without network | still running after 10 s; the picture of the first window is the same file as on 0.5.7 | the same |
| Issue texts, against released 0.5.9 | 8 changed, all from wrong to right: #1184, #1660, #1670, #1671, #1672, #1999 and the older #184, #188 | against the baseline 1 more passes (text 23) |
| Reproducers of what Qt needs | as on 0.5.7 | as on 0.5.7 |
| Nine programs on per-file local types | all as with GCC | all as with GCC, switches off and on |
| Examples of [`../0.5.7/regressions/`](../0.5.7/regressions/README.md) and [`../0.5.5/regressions/`](../0.5.5/regressions/), 16 file-order variations | as on 0.5.7 | as on 0.5.7 |
| 1,000 generated template programs | 0 wrong (released 0.5.9: 2 rejected) | 0 wrong |
| 1,000 generated `static` programs, 887 valid | 121 wrong or rejected, as released | 111 rejected, 0 wrong results |
| 10,000 generated overload programs (two seeds) | the same results as on 0.5.7, program by program in the listed samples and in every count | the same |

- The application is only started in a sandbox without network (it reports to the project's real Sentry); nothing that needs an account was exercised.
- `kit/build_compilers.sh` with the 0.5.9 source and the patches published here builds `sixfix`, `baseline` and `everything` compilers that are byte for byte the measured ones.

## Known limits

Those of [the 0.5.7 page](../0.5.7/README.md#known-limits) are unchanged: the baseline rejects 2 of 4,944 generated programs that the release builds, `FTLC_LAZYALL` can let a header template see another file's function, and everything on rejects more generated programs than the baseline.
New: everything on loses more of its header sharing than on 0.5.7, for the reason above.

## Not done

- Released 0.5.9 and the four-fix compiler on the application, to the end.
- Each kept baseline part alone, and each switch alone.
- The baseline with one word less in Qt on the application.
- Changes for #1673 and #1683.
- ftlc's own tests: the release does not ship them. The patches are evidence and a starting point, not merge-ready code.

## Files

| Path | What |
|---|---|
| `RECHECK-0.5.7-to-0.5.9.md` | output of [`../recheck.py`](../recheck.py) |
| `older-issue-texts-0.5.7-0.5.9.txt` | every issue text's example on both releases |
| `patches/` | the four fixes that the Widgets program needs, one file each; together they are `widgets-fixes-0.5.9.patch` |
| `regressions/` | the examples of #1999 and the nine programs on per-file local types ([`regressions/README.md`](regressions/README.md)) |
| `scripts/` | the merges, builds, checks and the session as run (paths are ours: `<qt>` is our project folder) |
| `raw/` | outputs of the measuring session (`session.txt`, `tables.md`, `widgets/`, `app/`), of the checks (`checks/`) and of the port (`port/`) |
| [`../../kit/patches/`](../../kit/patches/) | `widgets-fixes-0.5.9.patch`, `baseline-0.5.9.patch`, `everything-on-baseline-0.5.9.patch` |
