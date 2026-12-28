# Where ftlc 0.4.28's memory goes on a large Qt program, and what lowers the peak

> **Read with [`../final/`](../final/README.md)**, which measured everything together on an idle machine.
> - *Superseded:* the best peak of 11.20 GiB. With the two later template patches it is **10.5 GiB**.
> - *Superseded:* "the whole app was built but not run". It has since been run with change 1 alone and with "everything on", which includes 1+2+3, and passes its own tests both times.
> - *Affected:* wall times of "fixed", with and without the changes (116 to 131 s). About 20 s of them are `scratch_release` (in `src/front/sema_exprs.cpp`), a slow clean-up that our own fix for #203 added. Released ftlc does not contain it. The memory figures are not affected: `final/` has the same 18.4 GiB for its baseline.

Words used here. **Stock** is the released 0.4.28. **"fixed"** is stock plus our correctness fixes ([`../patches/series/01-correctness-fixes.patch`](../patches/series/)), without which it cannot compile Qt; it is the baseline of this chapter. **"levers"** is "fixed" plus our speed changes (patches 02 to 17 of the same series) with these switches on, a set also called `ALL`: `FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_SCRATCH=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_SIG=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3`. **Whole app** is acquisition-qt with Qt and its libraries: 993 C and C++ files plus 1,153 precompiled objects.

**Result.** The whole app (Qt Widgets, Network, SQL, OpenSSL and the app itself in one command) peaks at **18.40 GiB**. Three
prototype changes, 357 lines of diff together, bring that to **13.92 GiB**. Added to the separate speed switches ("levers"), the peak goes from
16.06 to **11.20 GiB**.

Every number is marked `measured`, `estimated` or `not checked`. MB and GB in the tables are binary (MiB, GiB), as in ftlc's own `MEM` lines.

## 1. Candidates, ranked by saving at the peak of the whole app

### Prototyped and measured

Each is off unless its environment variable is set. Baseline "fixed": 19,295,132 KB, repeated 19,281,176 KB.

| # | Change (switch) | Peak, KB | Saving | Evidence |
|---|---|---|---|---|
| 1 | Share function-pointer thunks between signatures that pass the same machine words (`FTLC_MEM_ARMS`) | 15,940,160 | **3.20 GiB, 17.4%** | measured, one run |
| 2 | Free each part of the syntax tree as soon as the last function in it is lowered, and parts no lowered function uses before lowering (`FTLC_MEM_LOWER`) | 16,844,912 | **2.34 GiB, 12.7%** | measured, one run |
| 3 | Drop the nodes of a constant initialiser once its bytes are stored (`FTLC_MEM_INIT`) | 18,659,008; repeat 18,649,124 | **0.61 GiB, 3.3%** | measured twice |
|   | 1+2+3 | 14,595,904 | **4.48 GiB, 24.4%** | measured, one run |
|   | levers alone (`ALL`) | 16,842,668 | 2.34 GiB, 12.7% | measured, one run |
|   | levers + 1+2+3 | 11,745,916 | **7.20 GiB, 39.1%** | measured, one run |

On the smaller Widgets program the order differs: there 1 saves nothing and 3 saves most (section 3).

### Not prototyped: upper bounds

These are sizes of what exists, not savings. Sizes are for "fixed", whole app.

| # | Idea | Upper bound | Where it counts | Evidence |
|---|---|---|---|---|
| 4 | Release tokens before analysis ends | 2.06 GB (91.6 M tokens x 24 bytes) | end of analysis only | size measured; feasibility not checked (delayed bodies re-read tokens) |
| 5 | Do not keep a `Var` per parameter for functions without a body, or dropped ones | 1.24 GB (7.54 M `Var` x 176 bytes) | everywhere | size measured |
| 6 | Create each function type once (`Types::func` makes a new one per call) | 0.65 GB (3.49 M types and their vectors) | everywhere | size measured; number of distinct types not checked |
| 7 | 16-byte tokens instead of 24 | 0.68 GB | end of analysis only | estimated; feasibility not checked |
| 8 | Smaller `Func` for plain declarations | 0.47 GB (1.11 M x 432 bytes, and vectors) | everywhere | size measured |
| 9 | `Expr` of 56 bytes instead of 64 | 0.38 GB | until trees are freed; overlaps 2 and 3 | estimated |
| 10 | Give argument lists their exact size | 0.21 GB (7.3 M of 35.1 M slots used) | overlaps 2 | estimated from measured counts |

**There are three humps, and all must fall.** Memory is high at the end of analysis, the end of lowering and during optimisation. Once 1 to 3 are in,
the end of analysis is the highest, so 4 to 8 are the natural next steps; tokens then matter although they do not in the baseline.

## 2. What this machine needs

Machine: Intel Core Ultra 7 270K Plus, 24 cores, 30 GB of memory visible to Linux (32 GB fitted), Linux 7.3.9.

- `measured` The whole app **does build on this machine**, with a peak of 18.40 GiB, under a limit of 19,500 MiB that we set ourselves
  (systemd `MemoryMax`, no swap for the build). An instrumented run peaked at 18.87 GiB under the same limit.
- `measured` The system journal lists earlier builds stopped for memory. On 26 December, their recorded peaks were 11 to 18 GiB, at round numbers
  that match limits we had set (our notes: 18.5 GB "is no longer enough"). Several on 27 December stopped at 19 GiB; these include development compilers.
- So the statement "32 GB is not enough for a full build" is **not supported by our measurements**. It fits only when about 19 GB is really
  free, which on a desktop in use is not always so.
- `not checked` The smallest limit that works, and whether any earlier build also ran the whole machine out of memory (the kernel log needs
  administrator rights).

## 3. Process size after each phase

What the `MEM` lines mean (`src/driver/main.cpp:compile`, printed with `FTLC_MEMLOG=1` in our trees; not checked for the stock binary): the resident size of the process *at
that moment*, not a maximum.

- `parsed`: after `parse()` returned. For more than 64 files the parser's own tables have already been freed.
- `tokens freed`: after the token array is released. `lowered`: after `IR::lower`, trees still present.
- `trees freed`: after the tree is released. `optimized`: after optimisation **and** code generation.
- `rebuilt` is not a process size: it is the tree memory allocated while building virtual and function-pointer dispatchers.
- "Peak" is from `/usr/bin/time`.

Compilers: "fixed" and "levers" as defined at the top.

**Whole app** (MB; `measured`)

| | lexed | parsed | tokens freed | lowered | trees freed | optimized | peak | wall |
|---|---|---|---|---|---|---|---|---|
| fixed | 3296 | 16144 | 14068 | **18812** | 9103 | 15102 | 18843 | 123 s |
| + 1 thunks | 3249 | 14622 | 12545 | **15555** | 6801 | 11595 | 15567 | 118 s |
| + 2 lower and free | 3247 | **16153** | 14076 | 14510 | 8823 | 14638 | 16450 | 122 s |
| + 3 initialisers | 3250 | 15498 | 13422 | **18193** | 8951 | 14702 | 18222 | 131, 120 s |
| + 1+2+3 | 3275 | **14005** | 11928 | 11698 | 6591 | 11272 | 14254 | 116 s |
| levers | 2450 | 13300 | 11803 | **16419** | 8205 | 13989 | 16448 | 47 s |
| levers + 1+2+3 | 2445 | **11268** | 9771 | 10459 | 5841 | 10418 | 11471 | 41 s |

**Widgets program** (hello world, 808 inputs; `measured`)

| | lexed | parsed | tokens freed | lowered | trees freed | optimized | peak |
|---|---|---|---|---|---|---|---|
| fixed | 1442 | 6142 | 5387 | **6323** | 2678 | 4816 | 6325 |
| + 1 thunks | 1452 | 6149 | 5394 | **6336** | 2695 | 4812 | 6337 |
| + 2 lower and free | 1435 | **6144** | 5388 | 4456 | 2648 | 4721 | 6222 |
| + 3 initialisers | 1451 | 5699 | 4944 | **5880** | 2614 | 4715 | 5881 |
| + 1+2+3 | 1452 | **5691** | 4936 | 4414 | 2610 | 4679 | 5773 |
| levers | 865 | 4342 | 3961 | **4884** | 2216 | 4243 | 4885 |
| levers + 1+2+3 | 865 | 3870 | 3489 | 3517 | 2063 | **4095** | 4206 |

The Widgets differences below 10% were not repeated with the same binary; an earlier build of the same prototypes gave 5749 and 4226 for the two "1+2+3" rows.
Wall times for Widgets are left out: other work ran on the machine.

## 4. What the memory is

A copy of "fixed" with counters (`patches/instrumentation.diff`, `FTLC_MEMSTAT=1`) counted every arena object and walked all trees. The counters add 2.5% to the
peak. Whole app, `measured`:

| At the end of lowering | MB | share |
|---|---|---|
| Syntax trees (51.5 M expressions of 64 bytes, 12.2 M statements of 56, list headers) | 4072 | 21% |
| IR: instructions 2020, blocks 884, vectors in blocks 693, functions and the rest 974 | 4571 | 24% |
| `Var` (12.1 M) | 2032 | 11% |
| `Type` (8.9 M) and vectors | 1639 | 9% |
| `Func` (3.0 M) and vectors | 1568 | 8% |
| Class definitions (468 K) and vectors | 551 | 3% |
| Elements of argument and statement lists in reachable trees | 594 | 3% |
| Templates 152, method indexes 115, names 251, delayed bodies 88, other arena objects | 667 | 4% |
| **Not attributed** | **3333** | **18%** |
| Process | 19027 | |

- At the end of analysis (16,573 MB) there is no IR, but tokens (2111 MB) and token strings and macro data (310 MB) are present.
- The unattributed part is ordinary heap: lists of discarded nodes, hash tables, and memory the allocator holds but does not use. On Widgets, a
  g++-built copy with a counting allocator showed 1103 MB of live container data at this point, against about 1990 MB outside the arenas in the
  ftlc-built one. So up to 0.9 GB there may be allocator slack; the two builds use different allocators, so this is `estimated`.

**Generated dispatch functions** are the largest single cause at the peak. 688,756 of the 902,018 functions lowered (76%) are generated. Their trees
take 1068 MB and their variables 375 MB, before counting their `Func` and IR. `src/front/sema_funcptr.cpp:build_fn_dispatchers` (lambda `arm_of`)
makes one thunk per pair of dispatcher signature and target function. Sharing leaves 173,050.

**Discarded nodes.** 1909 MB of the 4072 MB of trees (25.0 M expressions, 4.5 M statements) are reached from no function or field. On Widgets, samples of who
allocated them show about 40% under `Parser::global_var_init` (constant tables, one or more 64-byte nodes per element) and about 20% under
`Parser::build_dispatcher`, called again by `Parser::finish_polymorphism`. On a QtCore test it is 78% constant tables.

## 5. Memory for code that is never used

Whole app, "fixed", at the end of lowering, `measured`:

| | count | MB |
|---|---|---|
| Bodies analysed but never lowered: trees and lists | 546,359 | 719 |
| ... their variables | | 201 |
| ... their `Func` objects and vectors | | 313 |
| Class template instances completed, whose layout no lowered code reaches | 380,490 (94% of completed ones) | 444 |
| ... member functions of template instances with a body never analysed | 355,044 | 146 |
| Class template instances only named, never completed | 5,605 | 5 |
| Functions declared outside template instances, without a body | 1,105,077 | 486 |

- **For issue #92:** instances that are only *named* cost almost nothing here. The cost is in instances that were *completed*. "Not
  reached" does not prove completing them was unnecessary: the language requires many of them, for example for traits and overload resolution.
- With the levers, trees of bodies never lowered fall from 719 to 468 MB, and discarded nodes from 1909 to 1158 MB.
- `not checked` How many of the 1.1 M declarations are never referred to.

## 6. Lower a function, then free its tree

**During the lowering phase this works** (change 2). It takes 4.3 GB off the lowering hump (18,812 to 14,510 MB). The peak falls by
only 2.3 GiB because the end of analysis then becomes the highest point.

How: `src/ir/lower.cpp:LowerTrees::plan` first walks every tree reachable from the roots and records which 2 MB chunks each function uses. Chunks nobody
uses go at once; the others go when their last function is lowered. Lowering takes 2.3 s instead of 1.4 s on the whole app.

**Lowering during analysis probably does not pay on its own** (`estimated`). For the functions that are lowered, the IR is 2.2 times as large as the trees it
replaces (4571 against 2037 MB). It would raise the end-of-analysis hump unless machine code were also generated and the IR freed. It is also blocked by
steps that need the whole program, all at the end of `src/front/parser.cpp:Parser::run`: `drain_lazy`, `finish_exceptions` (who can throw), `finish_polymorphism`
and `build_fn_dispatchers`, and the variable numbering in `Lowerer::run`.

## 7. How memory grows with program size

| `measured` | tokens | peak, KB | bytes per token |
|---|---|---|---|
| One QtCore test, levers build with switches off | 12.7 M | 1,929,784 | 155 |
| Widgets, same | 33.3 M | 6,476,912 | 199 |
| Whole app, fixed | 91.6 M | 19,295,132 | 216 |
| Widgets, levers | 16.6 M | 5,002,648 | 309 |
| Whole app, levers | 65.7 M | 16,842,668 | 262 |
| Whole app, levers + 1+2+3 | 65.7 M | 11,745,916 | 183 |

Growth is somewhat faster than the token count without the levers. The levers skip tokens that cost little, so bytes per token rise while the total falls. Bytes per
source line were not measured.

## 8. How far the prototypes can be trusted

`patches/three-prototypes.diff` applies to "fixed" and to the levers source.

| Check | 1 thunks | 2 lower and free | 3 initialisers | 1+2+3 | levers + 1+2+3 |
|---|---|---|---|---|---|
| 19 QtCore tests against GCC | in 1+2+3 | in 1+2+3 | in 1+2+3 | 19 SAME | 19 SAME (a) |
| Widgets program prints what the baseline prints | yes | yes (b) | yes (b) | yes | yes |
| Program identical to the baseline's | no, by design | yes (c) | yes (c) | no | no |

(a) The helper object files came from the cache, compiled with 1+2+3 but without the levers.
(b) Checked with an earlier build of the prototypes. For 3 a safety rule changed since; the final version is covered by 1+2+3.
(c) Whole app, except the build time stored in it; Widgets byte for byte.

**When this was written, the whole app was built but not run with any of these changes** (since done, see [`../final/`](../final/README.md) section 3), so for change 1 the evidence is the 19 tests and the Widgets program.

Known limits. These are experiments to measure savings, not finished patches:

- **3** first crashed when compiling single files with `-c`: a function that already existed received its body while an initialiser was being read. The rule is now that nodes are
  dropped only if no statement was created meanwhile. It still depends on a hand-made list of places that keep expressions (`Parser::expr_refs`).
  Not creating nodes for constant table elements at all would be cleaner.
- **2** must know every function before it starts. One found later could already have lost its tree. None were found on the QtCore test; for Widgets and the app the evidence is the
  identical program. "Declared but never defined" errors lose their "used here" position. Builds with debug information were not checked.
- **1** shares a thunk only for the same target, the same kind and size of each parameter and result, and the same conversion. Unusual calling cases beyond Qt were not checked.

## 9. Files

- `patches/three-prototypes.diff`, `patches/instrumentation.diff`
- `scripts/`: `build.sh`, `run.sh` (QtCore test or Widgets), `app.sh` (whole app), `instrument.py`, `samples.py` (who allocates), `build-gcc.sh`
- `raw/app-final-*.txt`: whole-app runs. `raw/w-m2-*.txt`, `raw/w-m4-*.txt`: Widgets. `raw/*-stat.txt`: counters. `raw/core19-*.txt`: the 19 tests.
  `<qt>` in raw logs stands for our working folder. Not published: three dumps of allocation samples (0.9, 1.6 and 5 MB, `core-m1-samp`, `core-samples`, `widgets-samples`; `scripts/samples.py` makes them, `raw/widgets-unreached-nodes.txt` and `raw/core-m2-samp*.txt` are kept) and the changed copy of the g++ library header `bits/new_allocator.h` that `build-gcc.sh` needs.
