# Building a Qt 6 application with ftlc 0.4.28: what it costs, why, and what cuts it

This is a report for ftlc's maintainers. It measures one large workload, explains where its time and memory go, and
gives a set of reference patches (about 2,400 added lines in all) that take the build from **105 s and 18.4 GiB to
36 s and 10.5 GiB**, with the checks we ran on them. Every number names the compiler and command behind it, and each chapter marks its claims as
measured, estimated or not checked.

Everything is pinned to ftlc 0.4.28 (x64-linux). Nothing here has been run on ftlc's own test suite, because the
release does not ship one. Treat the patches as evidence and as a starting point, not as merge-ready code.

> **Update, 2026-12-28: ftlc 0.5.0.** The same builds were measured again on the day 0.5.0 came out:
> [`update/0.5.0/`](update/0.5.0/README.md). Whole application, two runs each:
>
> | | 0.4.28 | 0.5.0 |
> |---|---|---|
> | Baseline (release plus our correctness fixes) | 104.1 / 105.1 s, 18.4 GiB | 139.4 / 145.0 s, 15.6 GiB |
> | Everything on (our changes, carried over to 0.5.0) | 36.2 / 34.9 s, 10.5 GiB | 36.2 / 33.3 s, 9.7 GiB |
> | Everything on except delayed function bodies | 41.2 / 41.4 s, 11.1 GiB | 40.5 / 39.6 s, 10.1 GiB |
>
> Released 0.5.0 still needs the same correctness fixes, plus one (#885). It reuses far fewer headers than 0.4.28
> (#890), which is why its baseline is slower; its records are smaller, which is why the peak is lower. One of our
> changes is no longer needed, the others save as much as before or more. The rest of this page is unchanged and
> describes 0.4.28.
>
> **0.5.3, same day:** ftlc now has four of the speed changes itself (#863, #864, #867, #869) and repairs #862 and
> #404. They are small ones for Qt: the Widgets program costs what it did, and the released compiler still stops with
> the same 403 errors ([`update/0.5.0/`](update/0.5.0/README.md#053)).
>
> **0.5.4 and 0.5.5, 2026-12-29:** [`update/0.5.5/`](update/0.5.5/README.md). 0.5.4 changes nothing here. 0.5.5 repairs
> the examples of twelve of our issues, but the released compiler still stops on the Widgets program (459 errors) and
> has four new bugs, among them a loop that makes its baseline slower (#1040, #1082, #1083, #1089). Whole
> application, two runs each: 0.5.5 baseline 212.9 / 221.2 s and 15.2 GiB; everything on 35.5 / 37.7 s and 9.8 GiB.
> With the one-line fix for that loop the baseline takes 112 s (one run).
>
> **0.5.6, 2026-12-30:** [`update/0.5.6/`](update/0.5.6/README.md). A small release for this workload: it repairs #1040, the
> released compiler still stops on the Widgets program (402 errors), and the builds cost what they cost on 0.5.5. Whole
> application, two runs each: 0.5.6 baseline 215.3 / 221.3 s and 15.2 GiB; everything on 38.7 / 40.3 s and 9.7 GiB. Its vector iterators are
> now class types, which brought two new problems: Qt's test library no longer compiled (#1660, fixed in our baseline), and
> comparing vector iterators takes time that grows with the square of the number of vector types (#1661; Qt does not show it).
>
> **0.5.7, same day:** [`update/0.5.7/`](update/0.5.7/README.md). The largest step towards building Qt as released that we have measured: it reworks how the
> files of one command are kept apart, repairs the examples of 17 of our issues and has the one-line change of #1089. The released
> compiler now stops on the Widgets program with 3 errors instead of 402. That program needs two fixes (#1670, #1671); the application
> needs a third (#1672) and older parts of our baseline. The three are faults that are new for Qt in this release. Whole application, two runs each: 0.5.7 baseline
> 115.3 / 117.9 s and 14.4 GiB; everything on 50.5 / 52.8 s and 10.7 GiB. Everything on is slower than on 0.5.6 because our
> change that reads a header once for all files cannot share a header with an unnamed namespace on 0.5.7.
>
> **0.5.8 and 0.5.9, same day:** [`update/0.5.9/`](update/0.5.9/README.md). 0.5.9 changes nothing for these builds; 0.5.8 does. The released compiler
> still stops on the Widgets program with 3 errors, and that program now needs four fixes (#1670, #1671, #1672 and the new #1999). Since 0.5.8 a
> header with a lambda in a `static` function is read again for every file, which is right but costs time: whole application, two runs
> each, 0.5.9 baseline 134.0 / 130.5 s and 14.8 GiB, everything on 69.1 / 69.3 s and 12.9 GiB (0.5.7 in the same session: 115.6 / 125.3 s and 54.0 / 55.5 s).
> One Qt header causes nearly all of it: without one needless `static` in it, everything on takes 56.2 / 55.4 s and 10.8 GiB.
>
> **0.5.10, 2026-12-31:** [`update/0.5.10/`](update/0.5.10/README.md). No change for these builds: the same 3 errors with the released compiler, the same
> four fixes, and times and memory as on 0.5.9 within the variation between runs. The kit is now for 0.5.10.
>
> **Follow-ups, 2026-12-28:** [`follow-ups/`](follow-ups/README.md) looks at the fork `pakompom/ftlc` (separate
> machine-code objects: the application in 23 s with a 3.9 GiB peak, edits rebuilt in about a second) and at ftlc's
> plugin system (no saving for this workload), and at a compiler that stays alive and forks for each build (rebuilds
> in 1.3 to 2.4 s after an edit, at 9 GiB held; the fork does better), and at grouping Qt's sources into unity files
> (the fork's clean build of the application in 14 s instead of 25 to 28 s, with no compiler change).
> **2026-12-29:** a prototype that parses the shared headers once and forks a process per file halves the fork's
> compile work with byte-identical objects, but saves almost no time; one edit (0.28 s) is bounded by work outside the compile.
>
> **Only the latest release is maintained, since 2026-12-29.** ftlc releases come several a day and none is long-term, so our
> patches are carried forward to the newest release we measured (now 0.5.10) and not ported back. [`kit/`](kit/README.md) builds
> compilers for that release only. This page, [`patches/`](patches/), [`final/`](final/) and [`blockers/`](blockers/) stay as the
> record of 0.4.28: their patches are frozen, and those that contain our fix for #119 have its first version, which rejects
> valid programs ([`update/0.5.5/fix119/`](update/0.5.5/fix119/README.md)). The kit patches for 0.4.28 to 0.5.4 are in the tag
> [`with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases), those for 0.5.5 in the tag
> [`with-0.5.5`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.5), those for 0.5.6 in
> [`with-0.5.6`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.6), those for 0.5.7 in
> [`with-0.5.7`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.7), those for 0.5.9 in [`with-0.5.9`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.9).

## The workload

- **The application:** [acquisition-qt](https://github.com/smallcatlabs/acquisition-qt) at commit `50b9e87` (sources
  unchanged; two CMake files have local changes), a Qt Widgets desktop program, built together with Qt 6.12.1 (Core, Gui, Widgets, Network, Sql and plugins), QtNetworkAuth,
  OpenSSL and the application's libraries, all from source in one ftlc command at `-O3`: 993 C and C++ files plus
  1,153 precompiled objects.
- **The Widgets program:** a Qt Widgets hello world built the same way (664 C++ files plus 144 objects). It is the
  small workload used for most experiments. [`kit/`](kit/) builds it from a pristine `qtbase` 6.12.1 checkout with a
  compiler you choose: g++, python3 and `patch` are enough, no CMake. We ran the kit in a sandbox without network
  that hid all our other files; the released compiler stops with 283 errors there, and the patched ones give the
  expected program.
- **Machine:** Intel Core Ultra 7 270K Plus, 24 cores, 30 GB of usable memory, Linux 7.3, GCC 16.2.1 as the reference.

The released 0.4.28 cannot compile either workload. The Widgets program needs six fixes (#116 in two cases, #119,
#125, #183, and #211, which is silent wrong code: without it the program builds and crashes at start). The
application's own files need six more (#121/#147, #122, #184, #188, #202, #203). See [`blockers/`](blockers/).

So every Qt measurement uses a **baseline** of 0.4.28 plus our correctness fixes
([`final/patches/baseline-0.4.28.patch`](final/patches/)). "Everything on" is the baseline plus all the changes below.

## Result

Whole application, two runs each, idle machine ([`final/`](final/)):

| | Wall time | Analysis (one thread) | Peak memory |
|---|---|---|---|
| Baseline | 104.1 / 105.1 s | 71.5 / 71.9 s | 18.4 GiB |
| + the front-end and dispatcher changes of patches 04 to 13 (07 is already in the baseline) | 54.7 / 54.7 s | 34.4 / 34.3 s | 17.3 GiB |
| + delayed function bodies | 48.7 / 46.5 s | 28.1 / 26.4 s | 16.0 GiB |
| + `co_await` repair and two template changes | 42.1 / 40.8 s | 21.9 / 21.7 s | 15.1 GiB |
| + three memory changes: **everything on** | **36.2 / 34.9 s** | 20.5 / 20.4 s | **10.5 GiB** |
| **Everything on except delayed function bodies** | **41.2 / 41.4 s** | 25.5 / 25.3 s | **11.1 GiB** |

The last row is there because delayed function bodies hide errors in unused functions (see below).

The Widgets program goes from 32 s and 6.2 GiB to 12 s and 4.15 GiB.

Times are only comparable between runs made close together. Some hours after these runs the same Widgets build took
36 to 39 s instead of 32 s, with the same program and peak memory but more page faults and system time; we did not
establish why. Peak memory and instruction counts repeat.

Both headline builds pass every check we have: 19 QtCore tests print what the GCC builds print, the application's own
189 test programs pass all 3,424 checks, and the application starts and shows a first window identical to the
baseline's. The limits of those checks are listed under "How results were verified".

## The changes, ranked by what they save on the whole application

Savings are for each change alone over the baseline (one run each; the baseline varies by about 2 s), with two
exceptions: the first row was measured as a group, and delayed function bodies were measured on top of that group.

| Change | Time saved | Peak saved | Reproduces on released 0.4.28 without Qt | Where |
|---|---|---|---|---|
| The front-end and dispatcher changes of patches 04 to 13 without 07 (header memo, operator index and result memo, friend access, dispatcher cases and others) | 50 s | 1.1 GiB | operator lookup: yes (#493) | [`patches/`](patches/) 04-13 |
| One token erase per `operator co_await`, each moving every later token | 16 s | none | yes: 800 classes take 7.6 s, 0.08 s repaired | [#864](https://github.com/rysana-os/ftlc/issues/864) |
| Share the generated thunks for function pointers between signatures that pass the same machine words | 8 s | 3.2 GiB | not tried | [`memory/`](memory/) |
| Free each part of the syntax tree once the last function in it is lowered | none (lowering 1 s slower) | 2.3 GiB | no: in generated programs the peak comes later, in the back end | [`memory/`](memory/) |
| Delayed function bodies: analyse a body only when something uses it | 6 to 8 s | 1.2 GiB | yes, with the patch | [`patches/`](patches/) 14 |
| `constexpr auto` variable template recomputed at every use | 5 to 6 s | 0.6 GiB | yes; also ends valid code in "token stream capacity exceeded" | [#863](https://github.com/rysana-os/ftlc/issues/863) |
| Drop the nodes of a constant initialiser once its bytes are stored | none | 0.6 GiB | not tried | [`memory/`](memory/) |
| `__type_pack_element` is cubic over a pack | none | 0.3 GiB | yes: 400 types take 1.7 s and 1.0 GiB | [#865](https://github.com/rysana-os/ftlc/issues/865) |

Notes on this table:

- **Patches 04 to 13 were not measured one by one on the application.** On the Widgets program the header memo (a
  header read again under the same macro state is not lexed again) alone takes 32.2 s to 22 s, and the operator index
  (operators are found through an index instead of a scan of every declared operator) alone to 26.7 s. Patches 12 and
  13 give nothing measurable there, and 11 adds nothing once the operator index is in. The header memo also repairs
  four wrong-result bugs we filed (#386, #388, #389, #390).
- **Delayed function bodies are the risky one.** They hide errors in unused free, static, inline and out-of-class
  functions (0 of 12 kinds of error reported, against 12 of 12), which is what #421 objects to for templates. During
  development they produced seven wrong-context mistakes, one of them a silent wrong result that neither the Widgets
  program nor the 19 QtCore tests caught. We suggest them only as an option that is off by default, which is why the result table gives both headlines.
- **Thunk sharing changes the generated program by design** (it is 8% smaller). It passed all checks, but should be
  tested with calling conventions that Qt does not use.
- **A known fault in the combined patch:** with every change applied, a 0-byte source file together with a C object
  stops the compiler with `FTLC_TAIL: an empty file`. The baseline patch is not affected.
- **Not in the table:** a switch of ours that runs the back end at its level 0 brings everything-on to 30 s and
  10.2 GiB, for a less optimised program.

## Where the time goes

From sampling profiles of both workloads ([`profile/`](profile/)). Shares are of analysis in the baseline as it was
when profiled, which still contained a slow clean-up of our own (see "Corrections"), so read them as rough. Most were measured on the Widgets program only; each line says which.

- **Operator lookup** is the largest single cost: about 43% of analysis (Widgets program). The time for one
  `a + b` grows with the number of `operator+` declared anywhere (#493).
- **Analysis outside function bodies** is 26% in the Widgets program and about 44% in the application. In the
  application the parts are: the `co_await` erase above (16%), class template instances that declarations ask for
  (14%, of which up to 8 points were our own clean-up), function-pointer dispatchers rebuilt after every C++ file (7%), the declarations themselves (4%).
- **Function bodies the program never uses** take about a third of analysis (Widgets program, one run).
- **Reading:** half of the reading time of the Widgets program is `Preprocessor::note_dep` replaying a reused header's macro tests
  into every header still open (#393).
- **Repeated headers are not what makes analysis slow.** Declarations an earlier file already brought in are more than
  half of the tokens but 1.6% of analysis time in the Widgets program and 3.2% in the application. ftlc already reuses
  ordinary guarded headers; it reads a header again when the header declares a `static` function without a body or a
  non-const `static` variable, has no guard, is C, or is part of an include circle ([`reproducers/`](reproducers/)).
- **After the speed changes the profile is flat:** no function is above 4% in the Widgets program. There is no
  profile with everything on. In the application 20 of 36 s is still analysis on one thread.

## Where the memory goes

Process size after each phase, whole application ([`memory/`](memory/), [`final/`](final/)):

| | Read | Analysed | Tokens freed | Lowered | Trees freed | Optimised |
|---|---|---|---|---|---|---|
| Baseline | 3.2 GiB | 15.8 GiB | 13.7 GiB | **18.4 GiB** | 8.9 GiB | 14.8 GiB |
| Everything on | 2.4 GiB | **10.0 GiB** | 8.6 GiB | 9.4 GiB | 5.5 GiB | 9.9 GiB |

- **The baseline's peak is at the end of lowering,** because every syntax tree is kept until all IR exists.
- **Generated dispatch functions are 76% of all functions lowered** in the application (688,756 of 902,018).
  Function-pointer dispatchers are also updated after every C++ file (#866), and the same 1,600
  classes need 327 MB in one file but 7.3 GB in 1,600 files for virtual dispatchers (#391).
- **1.9 GiB of the 4.0 GiB of syntax trees is reachable from nothing.** Nodes of constant initialisers are about 40%
  of that in the Widgets program; the split was not measured for the application.
- **Class template instances that are only named cost about 5 MB,** so #92 (instances are made when a template is merely named) matters little for memory.
  Completed instances that no lowered code reaches cost 444 MB.
- **3.3 GiB, 18% of the process at the end of lowering, is not attributed.**
- **With everything on, two humps are level:** the end of analysis and the back end, with the end of lowering 6%
  below. The memory chapter lists what is large at the end of analysis, measured with all changes off, as upper
  bounds and not savings: tokens (2.1 GB, 24 bytes
  each), one `Var` per parameter of functions without a body (1.2 GB), a new function type per `Types::func` call
  (0.65 GB), `Func` records of plain declarations (0.5 GB).
- **Scaling** on generated code is linear: about 2.1 KB per source line.

## Compared with GCC on the same files

GCC 16.2.1 compiling the same 991 source files takes 84 to 85 s on 24 cores and about 2,000 CPU seconds, without
linking. ftlc's baseline uses 184 CPU seconds for the whole build, and 90 with everything on. Per source line that is
11 and 22 times less CPU than GCC.

What a user waits for is different, because GCC users build Qt once:

| | GCC, Qt already built | ftlc baseline | ftlc, everything on |
|---|---|---|---|
| Clean build of the application | 72 s | 105 s | 36 s |
| One `.cpp` changed | 4 s | 105 s | 36 s |
| A widely used header changed | 58 s | 105 s | 36 s |

The GCC column is from earlier measurements and was not repeated. ftlc repeats all front-end work after any edit,
even with `--cache` (#675).

## How results were verified

- **19 QtCore tests:** each prints what its GCC build prints.
- **Widgets program:** prints what the baseline's prints.
- **The application's own tests:** 189 programs, 3,424 checks, all passing.
- **The application itself:** it starts, still runs after 10 s, writes the same log, and its first window is a
  byte-identical picture to the baseline's.
- **No network:** in every run reported here the application and its tests ran in their own network namespace with
  nothing but loopback, an empty home directory and a cleared environment ([`verify/`](verify/)), so no connection
  can leave. One gap: a name lookup through the system resolver's local socket would still be answered; the
  application reported "Host not found". You need no account for the game service the application talks to.

Limits:

- Nothing after the login window was exercised by hand, and nothing that needs the live service.
- The test runner is built without TLS, so HTTPS was not checked.
- The intermediate steps of the result table were built but not run as applications; their Widgets programs were run.
- ftlc's own tests, other targets and debug builds were not run.

## Corrections to things we said earlier

- **Our earlier "before" figure was too high.** Our own fix for #203 added a slow clean-up (`scratch_release`): about
  20 s and 31% of the instructions of the compiler behind our earlier figures of 121 to 124 s. The baseline here removes it.
  The profile chapter was measured before this was noticed and says where its shares are affected.
- **Our fix for #190 had a regression:** it rejected 346 of 7,000 generated valid multi-file programs that the
  released compiler accepts. The corrected version, used here, rejects none ([`blockers/`](blockers/)).
- **The first version of our fix for #119 rejected valid programs** that the released compilers accept (found
  2026-12-29), and no check of ours caught it. The 0.5.5 patches carry a corrected version since that day; it is better
  and still not complete. The patches for 0.4.28, 0.5.0 and 0.5.3 still have the first version. Example, the correction
  and a generator of programs for that family: [`update/0.5.5/fix119/`](update/0.5.5/fix119/README.md).
- **"The same header is read four to five times" overstated the cost** (see "Where the time goes").
- **"Build all dispatchers once, after the last file" is not safe as a simple change:** small programs were correct
  and memory fell from 3.5 GB to 0.3 GB, but the Widgets program no longer compiled.
- **The slow library we blamed on compile-time evaluation** (glaze, a JSON library) was the two template problems in
  the table.
- **The whole application does build on a 32 GB machine.** It peaks at 18.4 GiB. The earlier builds that were killed
  for memory stopped at sizes that match caps we had set; whether the machine itself ever ran out was not checked.

## Issues

The index issue for this report is [#870](https://github.com/rysana-os/ftlc/issues/870).

Filed from this work, in rough order of effect on this workload: #493 (operator lookup), #675 (rebuilds), #391
(virtual dispatchers), #393 (macro tests), #386, #388, #389, #390 (wrong results from header reuse), #701
(feature-test macros), then #357, #392, #394, #404 to #407 and #409. [`blockers/`](blockers/) lists every
correctness issue the workload depends on, including some filed by others and some not yet filed. #139 and #132 are
closed as tracked in #90 and still reproduce on 0.4.28.

Filed together with this report, each with a reproducer for the released compiler and, where we have one, a reference
patch (the texts are in [`issues/`](issues/)):

| Issue | Subject |
|---|---|
| #864 | One token erase per `operator co_await` |
| #863 | `constexpr auto` variable template computed again at every use; can end in "token stream capacity exceeded" |
| #865 | `__type_pack_element` and `std::tuple_element_t` are cubic over a pack |
| #866 | Function-pointer dispatchers are updated after every C++ file |
| #867 | Access checks in a friend operator are quadratic |
| #868 | One `static` function declaration in a header stops its reuse |
| #869 | Each unscoped enum in a class scans all earlier enumerators of that class |
| #862 | A local `int (n::B<int>::*p)()` is rejected (found on the way; not a cost) |

Filed after the 0.5.0 release (2026-12-28): #885 (a `static` variable of a header is shared between two files when
two other headers include each other; wrong code on both releases, and it stops the application's build on 0.5.0),
#890 (0.5.0 reads headers again far more often: the application's build went from 106 s to 143 s) and a comment on
#202 (its limit is lower on 0.5.0).

Comments with new measurements went to #391, #386 and #393. Three drafts in `issues/` were not posted: 82 (pack
indexing, probably covered by #359), 83 (#92 already has such examples) and 86 (#132 is tracked in #90).

## What is in this repository

| Folder | Contents |
|---|---|
| [`final/`](final/) | All changes together: the result table, per-change savings, checks, the GCC comparison, combined patches |
| [`memory/`](memory/) | Memory by phase, by kind of object and by unused code; the three memory changes |
| [`profile/`](profile/) | Sampling profiles before and after; the `co_await` finding |
| [`patches/`](patches/) | The 17-patch series against clean 0.4.28, changes 04 to 15 each measured and checked alone |
| [`blockers/`](blockers/) | What the released compiler needs to compile Qt; our Qt-side changes; the #190 regression |
| [`reproducers/`](reproducers/) | Generators that show each cost on the released compiler without Qt |
| [`issues/`](issues/) | The text of the focused issues and comments filed with this report, with reproducers and reference patches |
| [`kit/`](kit/) | Scripts to build the Widgets program from a pristine Qt 6.12.1 checkout with ftlc 0.5.10 (the latest release we measured), and a transcript of a from-scratch run with 0.4.28 |
| [`verify/`](verify/) | The scripts that run programs without network and compare results |
| [`update/`](update/) | A script and a plan for repeating this on a new ftlc release, with its output for 0.4.28 as reference |
| [`follow-ups/`](follow-ups/README.md) | Five later questions: the fork with separate compilation, plugins, a resident compiler, grouping Qt's sources, and reading the shared headers once |
| [`update/0.5.0/`](update/0.5.0/README.md) | The same builds with ftlc 0.5.0: what the release changed, the baseline and all changes carried over, patches against 0.5.0 |

## Licence

Everything written for this report (text, scripts, generators, test programs, measurements) is under the MIT licence
in [`LICENSE`](LICENSE). The patches to ftlc's source are changes to ftlc, which is MIT too. Not covered, because they
are other people's work under their own terms:

- the patches to Qt's source (`kit/patches/qtbase-6.12.1-ftlc.patch`, `blockers/raw/qtbase-working-tree.patch`) and the
  files in `kit/data/generated`, which follow Qt's licences;
- `kit/shim/third-party/xkbcommon`, which has its own licence file.

[`kit/README.md`](kit/README.md) has the details.
