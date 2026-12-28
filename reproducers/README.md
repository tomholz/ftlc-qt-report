# Four build-cost findings as small programs without Qt

> **Read with [`../final/`](../final/README.md) and [`../issues/`](../issues/README.md).** The runs on the released compiler stand. Changed since:
> - *Superseded:* the estimate "up to 5.9 s" for the two patches of section 2 on the application. Measured: about 5 s of analysis, all from 2a; 2b saves no time there but 0.3 GiB.
> - *Disproved:* "build each dispatcher once, after the last file" (section 4) is not safe as a simple change. A Qt Widgets program no longer compiles with it ([`../issues/`](../issues/README.md), "Corrections", 2).
> - *Answered:* the regression in "Bugs met on the way" comes from our fix for #190 ([`../blockers/`](../blockers/README.md) section 3).
> - *Affected:* columns of "our patched compiler" contain `scratch_release` (in `src/front/sema_exprs.cpp`), a slow clean-up that our own fix for #203 added. Released ftlc does not contain it. It runs for `requires` expressions, so the "baseline" column of the glaze table is probably too slow for that reason; how much was not measured.
> - The tables of the issue drafts were measured later, on a quieter machine and partly with other generator versions, and are often lower.

Words used here. **Stock** is the released 0.4.28. **"Our patched compiler"** ("levers" in scripts) is stock plus our correctness fixes ("fixed", "our fixes") plus optional speed changes, all in [`../patches/`](../patches/README.md). Its switches are environment variables: `FTLC_HDRMEMO=1` skips a header that is read again with the same macro state, `FTLC_LAZYALL=3` analyses a function body only when something uses it, `FTLC_MEMLOG=1` prints the process size after each phase.

Everything here is about compile time and memory. All 71 generated cases print the same with ftlc and g++ (where ftlc finishes), and every variant of ftlc that we compare writes a byte-identical program. In most cases ftlc is much faster than g++; the point is how its own cost grows.

| | In ten seconds | Command to see it on released ftlc 0.4.28 |
|---|---|---|
| **1** | Re-reading headers is already almost free, except in four situations. One unused `static int` in each of the 20 headers makes 400 files take 1.4 s and 2.0 GB instead of 0.06 s and 0.2 GB. | `gen.py h static 400 20 20` |
| **2a** | A `constexpr auto` variable template with an integer value is evaluated again at every use. With `constexpr int` it is evaluated once. | `chain.py 400 4000` : 1.5 s; with `int`: 0.02 s |
| **2b** | `__type_pack_element` and `std::tuple_element_t` over all elements of a pack are cubic: 400 types take 3 s and 1.3 GB (g++: 0.15 s, 0.06 GB). | `pack_element.py 400` |
| **3** | Peak memory is about 2.1 KB per source line, or 23 KB per small function, and grows linearly. Unused functions cost half as much. | `gen.py p 160 100` |
| **4** | A virtual dispatcher is built again for every file that adds a class: the same 1,600 classes need 0.33 GB in one file and 7.3 GB in 1,600 files. | `gen.py d virtual 16000 1600` |

2a and 2b come with small patches (10 to 20 lines). They are the cause of the "slow compile-time evaluation" we saw with the JSON library glaze. It is not evaluation that is slow.

## How it was measured

- Intel Core Ultra 7 270K Plus, 24 cores, 30 GB, Linux 7.3 x86-64. `FTLC_NOCACHE=1`, 24 threads (ftlc's default), g++ 16.2.1.
- Every run has a memory cap of 8 GB and a time limit of 300 s. Each value is given as two runs (`a / b`), or once if they agree. Memory is the maximum resident size of the largest process.
- Other work ran on the machine at times. Differences below about 20% mean little.
- `bench.py` does one run, `run_all.sh <1|2|3|4>` does all runs of a finding, `table.py raw/finding<N>.jsonl` prints them. All claims below are **measured** unless marked otherwise.
- g++ compiles the files separately and then links. "g++, 24 jobs" is wall time with 24 files at once; its memory is per process, so 24 at once need more than the number shown (not measured).
- Compilers: "stock" is the released 0.4.28. "Our patched compiler" is 0.4.28 with our fixes and optional speed changes; with the switches off it behaves like stock here.

## 1. Headers that are read again for every file

**What we found first:** in the whole Qt application, the same text is read 4 to 5 times (91 million tokens from 17.9 million places). **What the small programs show:** this is not true of headers in general. ftlc 0.4.28 already recognises a repeated header. With ordinary include guards, 400 files that each include 20 headers (7,300 lines in all) take 0.06 s. Including 20 standard headers from each header changes nothing (0.07 s). The cost comes back in these situations:

| Files | plain | `static` | `noguard` | `c` | g++ on `plain`, 24 jobs |
|---|---|---|---|---|---|
| 100 | 0.03 s, 83 MB | 0.32 s, 469 MB | 0.28 s, 435 MB | 0.25 s, 544 MB | 0.7 s, 67 MB |
| 200 | 0.04 s, 90 MB | 0.64 s, 937 MB | 0.53 s, 823 MB | 0.50 s, 1050 MB | 1.3 s, 67 MB |
| 400 | 0.06 s, 180 MB | 1.41 s, 1963 MB | 1.03 s, 1583 MB | 1.05 / 1.24 s, 2050 MB | not run |

g++ with one file at a time takes 25 s for the 200 files. On the C files g++ (gcc) with 24 jobs takes 0.4 s for 200 files, about the same as ftlc.

- `static`: each header has one unused `static int counter;`. The header is then never reused, and neither is any header that includes it.
- `noguard`: headers without include guards (each file includes each once).
- `c`: C files. Headers are never shared between C files.

A fourth situation is the most common one in Qt: headers that include each other in a circle, while the files enter that circle at different places. Here 200 headers with 10 classes each, every file includes about 26 of them directly, and every header includes 3 others (`order`: only earlier ones; `cycle`: any):

| Files | `order` | `cycle` | `cycle`, our patched compiler | the same with `FTLC_HDRMEMO=1` |
|---|---|---|---|---|
| 100 | 0.15 s, 151 MB | 0.27 s, 215 MB | 0.26 s, 216 MB | 0.15 s, 162 MB |
| 200 | 0.19 s, 207 MB | 0.44 s, 284 MB | 0.42 s, 287 MB | 0.18 s, 176 MB |
| 400 | 0.28 s, 179 / 238 MB | 0.54 s, 318 MB | 0.55 s, 324 MB | 0.25 s, 208 MB |

`FTLC_HDRMEMO=1` is our prototype: it records what a header asked of the macro table, and skips the header if the answers are the same again. It halves the `cycle` case. It does nothing for `static`, `noguard` and `c` (0 to 3% on all three). `FTLC_HDRMEMO=2`, meant for C files, also gives nothing on `c` here.

**Where in ftlc** (`src/front/preprocess.cpp`, read, and for `static` confirmed by the table below):
- `file_state_of` marks a header with internal-linkage state; `open_read` then clears `kept` for it and for every header being read around it.
- `shared_include`: when a header is included while it is still being read, every header in between gets `kept = false`, so none of them can be reused later. This is the circle.
- `sharing()` is false for C files.

What counts as state, with one such line in each of 20 headers and 100 files (one run each, on a busy machine; `static int counter;` itself took 0.3 to 0.6 s and 460 MB):

| Line in the header | Time | Memory |
|---|---|---|
| `static int helper(int);` (a declaration only) | 0.72 s | 455 MB |
| `static inline int next() { static int n; return ++n; }` | 0.46 s | 467 MB |
| `static inline int next() { return 1; }` | 0.04 s | 86 MB |
| `inline int next() { static int n; return ++n; }` | 0.03 s | 86 MB |
| `static const int counter = 1;` or `inline int counter;` | 0.08 s | 60 to 82 MB |

The first line has no state at all; it could probably be left out of the test (**not checked**).

**How this maps to Qt** (counted earlier on 0.4.26 with an instrumented compiler). Tokens read again: Widgets program 19.0 million in C++ files and 1.0 million in C files; whole application 28.7 million in C++ files and 41.7 million in C files. In the Widgets program the largest reason was "not kept" for a cause other than state (10.5 million, mostly circles). In the application, C files are the largest part. So for C++ the `cycle` case matters, and for the application the `c` case matters more.

```
python3 1-repeated-headers/gen.py h static 400 20 20      # <dir> <mode> <files> <headers> <classes per header>
ftlc -std=c++20 -O3 -w h/*.cpp -o a && ./a                # mode c: h/*.c, without -std
```

## 2. "Slow compile-time evaluation" with glaze: two causes, neither is evaluation

In the application, the bodies of glaze's functions took 7.1 s of analysis: 5.25 s in 456 instances of `combined_entry_element<T, I>()` and 0.62 s in `filter_indices_expand`. One struct with 80 members caused 5.0 s of it.

**What drives it:** the number of *members*, not the number of skipped keys, their length or the number of types. Time per instance in the application was the same for every index, and depends on the struct: 23.6 ms with 80 members, 1.6 ms with 19. With 80 members, 1 skipped key costs nearly as much as 26 (table below). The body names `count_members<T>`, a `constexpr auto` variable template that counts members by trying `T{any}`, `T{any, any}`, ... That count is redone in every instance.

**Correction of an earlier note:** "24 types cost the same 2.6 s as 12" was not a plateau. Such runs end early with `token stream capacity exceeded`, at the same point for 12 and 24 types (reproduced with 40 members and 20 keys: 3.55 s and 3.58 s, both with that error). Where the compiler finishes, 24 types cost twice as much as 12 (2.53 s and 1.21 s).

### 2a. `constexpr auto` variable templates are not remembered

`chain.py <depth> <uses>`: `depth_of<T, N>` is `depth_of<T, N - 1> + 1`, and 4,000 function instances read `depth_of<T, depth>`.

| Depth | stock, `auto` | stock, `int` | stock + patch, `auto` | g++, `auto` |
|---|---|---|---|---|
| 100 | 0.26 / 0.31 s, 227 MB | | 0.03 s, 57 MB | 0.17 / 0.12 s, 54 MB |
| 200 | 0.58 / 0.49 s, 424 MB | | 0.02 s, 48 MB | 0.10 s, 54 MB |
| 400 | 1.46 / 1.54 s, 812 MB | 0.02 s, 55 MB | 0.02 s, 50 MB | 0.21 / 0.15 s, 54 MB |

`count.py <members> <uses>` counts members as glaze does. It also shows that this pattern uses up the token stream:

| Members, uses | stock, `auto` | stock, `size_t` | stock + patch, `auto` | g++ |
|---|---|---|---|---|
| 20, 100 | 0.03 s, 64 MB | 0.00 s, 21 MB | 0.00 s, 21 MB | 0.06 / 0.13 s, 37 MB |
| 40, 100 | 0.08 s, 127 MB | 0.00 s, 21 MB | 0.00 s, 21 MB | 0.06 s, 38 MB |
| 80, 100 | **internal error**: token stream capacity exceeded | 0.00 s, 36 MB | 0.00 s, 41 MB | 0.08 s, 41 MB |
| 40, 400 | **the same internal error** | not run | 0.00 s, 41 MB | 0.10 s, 48 MB |

**Cause:** `src/front/sema_classes.cpp`, `Parser::var_template_ref`. The condition of `memo` contains `!deduced`, so values are kept in `var_tmpl_values_` only if the type is written out. In addition, an `auto` template whose initializer starts with `[` is taken for a lambda object (`once`), also when the lambda is called on the spot and yields a number. Such a value is then not stored anywhere.

**Trial fix:** `2-auto-variable-template/auto-memo.patch` (for 0.4.28, on with `FTLC_AUTO_MEMO=1`) stores type and value for `auto` too. `FTLC_AUTO_MEMO=3` also looks up class-type values before the initializer is parsed again; that gave no further gain here. With our patched compiler plus both patches of this section, the 19 QtCore test programs print the same as their GCC builds (switch at 0, 1 and 3). ftlc's own tests were not run.

**Workaround in user code:** write the type, `inline constexpr std::size_t`, instead of `auto`.

### 2b. `__type_pack_element` is a recursive template

`pack_element.py <types> [builtin|std]` reads the type of every element of a pack:

| Types | stock, `__type_pack_element` | stock, `std::tuple_element_t` | stock + patch, builtin | g++, builtin |
|---|---|---|---|---|
| 100 | 0.05 s, 58 MB | 0.12 / 0.10 s, 57 MB | 0.02 / 0.00 s, 25 MB | 0.17 / 0.10 s, 52 MB |
| 200 | 0.42 / 0.27 s, 221 MB | 0.44 / 0.30 s, 228 MB | 0.02 s, 41 MB | 0.11 s, 55 MB |
| 400 | 2.89 / 3.85 s, 1270 MB | 3.22 / 3.39 s, 1280 MB | 0.07 s, 70 MB | 0.17 / 0.13 s, 60 MB |

**Cause:** `src/rt/prelude/array_optional.hpp`: `__type_pack_element` is an alias of `__ftl_nth<N, Ts...>`, which peels off one type per step. All N of a pack together make about n²/2 instances, each with an argument list of up to n types. glaze prefers this builtin because it expects it to cost nothing.

**Trial fix:** `pack-element.patch` finds the element through a base class. A real builtin would be better. Our first attempt used `Ts...[N]` and ran into the bug listed under "Bugs met on the way".

### With glaze itself

`with_glaze.py <types> <members> <skipped keys>`; `-std=c++23 -w`. Stock cannot compile glaze, so the baseline is our patched compiler with all switches off.

| Types, members, keys | baseline | + 2a | + 2a + 2b | g++ |
|---|---|---|---|---|
| 1, 20, 26 | 0.41 s, 294 MB | 0.35 s, 247 MB | 0.33 / 0.24 s, 262 MB | 2.0 s, 507 MB |
| 1, 40, 26 | 0.77 s, 437 MB | 0.72 / 0.47 s, 306 MB | 0.23 / 0.16 s, 331 MB | 2.4 s, 561 MB |
| 1, 80, 26 | 2.30 / 2.75 s, 1183 MB | 0.92 / 1.00 s, 531 MB | 0.46 / 0.51 s, 278 MB | 2.8 s, 566 MB |
| 1, 80, 1 | 1.64 / 1.91 s, 865 MB | 0.62 / 0.73 s, 326 MB | 0.32 s, 150 MB | 3.0 s, 546 MB |
| 2, 80, 26 | **token stream capacity exceeded** | 1.69 / 2.00 s, 878 MB | 0.70 s, 376 MB | 3.9 s, 682 MB |
| 12, 20, 4 | 0.68 s, 623 MB | not run | 0.32 s, 429 MB | 3.7 s, 658 MB |
| 24, 20, 4 | 1.90 s, 936 MB | not run | 0.90 s, 519 MB | 6.0 s, 884 MB |

In a per-function profile of the 1, 80, 26 case (one run), the 212 instances of `combined_entry_element` go from 1270 ms to under 2 ms with 2a. `filter_indices_expand` stays at 287 ms with 2a alone.

**Estimate for the application** (superseded: measured about 5 s, see [`../final/`](../final/README.md) section 2): up to about 5.9 s of analysis. The two functions together took that long, and both causes are removed.

glaze users can avoid 2b today with `-DGLZ_DISABLE_TYPE_PACK_ELEMENT` (1, 80, 26: 1.81 / 2.08 s instead of 2.30 / 2.75 s).

### Stock 0.4.28 and `<glaze/glaze.hpp>`

```
glaze/api/type_support.hpp:33:18: error: static assertion failed   static_assert(glz::name_v<int64_t> == glz::name_v<long long>);
glaze/api/type_support.hpp:42:18: error: static assertion failed   static_assert(glz::name_v<uint64_t> == glz::name_v<unsigned long long>);
```

At that point `glz::meta<long long>::name` has the right value, but the concept `glz::named<long long>` is false. **Not reduced:** copies of the declarations around it compile. A guess that we tested gives a separate wrong result with the same symptom, `extra/early-concept/concept.cpp`: a class template that is only named through a pointer is instantiated at once and fixes the concept's answer before the specialization is declared (ftlc prints 0, g++ 1). Our patched compiler still has that one but compiles glaze, so it is not the cause of the two errors. With the two assertions removed, other errors follow.

## 3. Peak memory

`gen.py <dir> <files> <classes per file> [unused]`: classes with five short member functions defined outside the class; 5,500 lines and 500 member functions per file. In the normal case `main` reaches all of them; with `unused`, none.

| Files | Lines | stock, used | stock, unused | unused, with `FTLC_LAZYALL=3` | g++, 24 jobs |
|---|---|---|---|---|---|
| 40 | 220,000 | 0.27 s, 681 MB | 0.12 s, 343 MB | 0.06 s, 213 MB | 14.6 s, 290 MB per process |
| 80 | 440,000 | 0.54 s, 1120 MB | 0.22 s, 576 MB | 0.11 s, 309 MB | 26.5 s, 290 MB per process |
| 160 | 881,000 | 1.07 s, 2029 MB | 0.44 s, 1060 MB | 0.21 s, 522 MB | not run |

- From 80 to 160 files, each line adds 2.1 KB and each member function 23.8 KB. Unused functions add half of that (1.15 KB per line).
- g++'s memory does not depend on the number of files. It is 50 times slower on this input.
- `FTLC_LAZYALL=3` (our prototype: a body is analysed when something uses it) halves time and memory for unused functions, and changes nothing for used ones.

Process size after each step for 160 files (our patched compiler, `FTLC_MEMLOG=1`; it peaks at 1805 MB):

| | read | analysed | lowered to IR | end of optimization |
|---|---|---|---|---|
| used | 310 MB | 1062 MB | 1626 MB | 1800 MB |
| unused | 305 MB | 1053 MB | 883 MB | 265 MB |

Trees and IR do exist together after lowering (the step adds 560 MB on top of the trees). But **this program peaks during optimization, not at lowering**. So it reproduces the growth, and not the exact shape of the whole application, which peaked at lowering on 0.4.25.

## 4. Generated dispatch functions

`gen.py <dir> <virtual|pointer|direct> <targets> <files>`: 10 virtual functions with targets/10 classes; or functions of 10 signatures called through tables of pointers; `direct` is the same functions called by name.

**One file: cheap and linear.** Wall time, memory, program size:

| Targets | `virtual` | `pointer` | `direct` | g++ `virtual` | g++ `pointer` |
|---|---|---|---|---|---|
| 4,000 | 0.02 s, 100 MB, 0.11 MB | 0.03 s, 169 MB, 0.33 MB | 0.04 s, 100 MB, 0.06 MB | 2.6 s, 213 MB, 0.46 MB | 2.3 s, 180 MB, 0.36 MB |
| 16,000 | 0.08 s, 327 MB, 0.49 MB | 0.13 s, 359 MB, 1.44 MB | 0.64 s, 255 MB, 0.28 MB | 10.5 s, 517 MB, 1.80 MB | 8.9 s, 380 MB, 1.41 MB |
| 64,000 | 0.39 s, 997 MB, 1.96 MB | 0.65 s, 1122 MB, 5.74 MB | 8.6 s, 720 MB, 1.13 MB | not run | not run |

The generated functions are not a problem in themselves. Per target, `pointer` costs about 17 KB of memory and 90 bytes of program. (`direct` is slow at 64,000 for another reason: the calls are all in one function, and time grows with the square of its length.)

**The same 16,000 targets over more files:**

| Files | `virtual` | `pointer` | `pointer`, our fixes | `direct` | g++ `virtual`, 24 jobs |
|---|---|---|---|---|---|
| 1 | 0.08 s, 327 MB | 0.13 s, 359 MB | 0.16 / 0.32 s, 338 MB | 0.64 s, 255 MB | 10.5 s, 517 MB |
| 100 | 0.16 s, 631 MB | 0.22 s, 379 MB | 0.27 / 0.33 s, 279 MB | 0.09 s, 220 MB | 0.74 s, 70 MB |
| 400 | 0.43 s, 1982 MB | 0.44 / 0.67 s, 407 MB | 0.44 s, 333 MB | 0.09 s, 247 MB | 0.86 s, 86 MB |
| 1,600 | 3.6 / 3.9 s, **7336 MB** | 1.38 s, 908 MB | 1.36 s, 363 MB | 0.09 s, 256 MB | 1.58 s, 150 MB |

The 1,600-file `virtual` case is the only one in this folder where ftlc is slower than g++ with 24 jobs.

**Cause:** `Parser::finish_polymorphism` (`src/front/sema_classes.cpp`) calls `build_dispatcher` again after each file that adds a class to the family, with a case for every class so far. The old bodies stay in memory. With one class per file that is about n²/2 cases per virtual function. The counterpart for function pointers is `Parser::build_fn_dispatchers` (`src/front/sema_funcptr.cpp`); our fixes keep the statements of each case and reuse them, which removes most of the growth in memory (908 to 363 MB) but not in time. The fixes used here do not contain the similar change for virtual calls. An earlier test of that change on 0.4.26 (400 classes in 400 files) went from 932 to 179 MB. Building each dispatcher once, after the last file, should avoid both (not checked here; **checked since and not safe**: a Qt Widgets program no longer compiles, see [`../issues/`](../issues/README.md), "Corrections", 2).

## Bugs met on the way (in `extra/`)

Valid programs, g++ accepts all of them. Followed up in [`../issues/`](../issues/README.md): the first is #386 (draft 81), the second probably #359 (draft 82), the third #92 (draft 83).

| Folder | Compiler | What happens |
|---|---|---|
| `inactive-if-before-guard` | stock 0.4.28 and ours | Two files, three small headers with `#if 0` / `#endif` before the include guard: `redefinition of 'C2'`. Does not happen with `FTLC_HDRMEMO=1`. |
| `pack-index` | stock | C++26 `using type = T...[I];` in a class template: `sizeof` of it is 0 instead of 1 without a message (`wrong-type.cpp`); two valid uses are rejected. |
| `early-concept` | stock and ours | Wrong result, see section 2. |
| `fixes-regression` | **only our patched compiler** | `no matching function for call to 'measure(...)'` in the second file. Stock compiles it. Our fix for #190 causes this; a correction is in [`../blockers/`](../blockers/README.md) section 3. |

## What we did not do

- We did not run the Qt programs with the two patches of section 2 (done since, in [`../final/`](../final/README.md)).
- We did not run ftlc's own tests with any change.
- We did not test `static`, `noguard` or `c` with a fix; our prototype does not address them.

## Files

`1-repeated-headers/`, `2-auto-variable-template/`, `3-peak-memory/`, `4-dispatchers/`: generators and patches. `bench.py`, `run_all.sh`, `table.py`: running and printing. `raw/`: one line per run. Our compiler builds are not published.
