I wanted to keep FTLC's one-command build and make a small edit cost roughly as much as compiling the file I changed and linking the result. I tried two approaches in a local patch for [FTLC 0.4.28](https://github.com/rysana-os/ftlc/tree/0.4.28). The main implementation, `--separate`, starts a **fresh process on every build**. A second experiment, `--live`, keeps one parsed unity build in memory. Both options come from the patch.

The most useful result was the SQLite caller. Changing one SQL expression next to an unchanged 9 MB amalgamation took **177 ms with stock FTLC and 13 ms with the patch**. Editing the amalgamation itself took **101 ms**. Both edits rebuilt one of two files. The difference is what the compiler had to read and optimize inside that one file.

The companion file [`ftlc-incremental-0.4.28.patch`](https://gist.github.com/pakompom/2134784a8c688c2e92794c306e31c93e) contains the implementation, runtime, CLI documentation and regression tests. The numbers below come from a compiler built by applying that patch to the release. Build instructions and the test programs are at the end.

## Edit to linked executable

Median wall time in milliseconds. Each cell includes compiler startup, compilation and the final link. I ran each executable after stopping the timer and checked that the edit changed its behavior. The last column divides Clang's median by the separate build's median.

| Change | Sources rebuilt by `--separate` | Apple Clang 21 | Stock FTLC `--cache` | Patched FTLC `--cache` | Patched FTLC `--separate` | Clang / separate |
|---|---:|---:|---:|---:|---:|---:|
| Lua 5.4.8, integer `math.abs` | 1/33 | 84.9 | 104.6 | 102.8 | **17.7** | 4.8× |
| zlib 1.3.1, `zlibCompileFlags` | 1/16 | 69.6 | 41.7 | 44.9 | **10.6** | 6.6× |
| zlib 1.3.1, public version header | 16/16 | 271.7 | 44.0 | 49.8 | 47.1 | 5.8× |
| Box2D 2.4.1, `b2World::Step` | 1/46 | 146.2 | 42.7 | 45.8 | **16.3** | 8.9× |
| SQLite 3.46.1, caller query | 1/2 | 47.2 | 177.2 | 174.4 | **13.1** | 3.6× |
| SQLite 3.46.1, amalgamation function | 1/2 | 6,856.5 | 171.8 | 180.4 | **100.8** | 68.0× |

**Two comparisons matter.** The patched whole-program column controls for other compiler changes in the patch. On the SQLite caller, changing just the mode saved about 161 ms. For the amalgamation, most of the 68× difference against Clang already exists in stock FTLC. Switching modes on the patched compiler accounts for about 1.8×.

The public zlib header changed the inputs to every file. The separate build lost its main advantage and the stock median was slightly lower. The measured ranges overlap substantially. For this sort of change I would use whole-program compilation, especially when cross-file inlining matters.

### How I ran it

- Apple M4 Pro, 8 performance cores and 4 efficiency cores, 24 GiB of memory, macOS 27.2.1, native arm64. Apple Clang 21.0.0 (`clang-2100.5.3.3`). FTLC reported `0.4.28 (a64-macos, experimental)` for both builds.
- I bootstrapped stock and patched sources with the same source-built FTLC, regenerated each library image, and let each first-stage compiler build its own final executable at `-O3 -j8`. No PGO or extra runtime training. I used separate output paths and cache directories for each compiler, project and mode.
- I used `-O3 -w -DNDEBUG`, GNU C11 or C++17 and absolute source paths. FTLC got the full ordered source list and `-j8` on each invocation. Clang started with eight parallel `-c` jobs at most. On a single-file edit it got the edited source **and the other existing objects in one driver invocation**. That gives Clang the dirty file for free. The header test rebuilt all its readers in parallel and linked them. No LTO, PCH, external compiler cache or build-system startup.
- A monotonic timer surrounded the subprocess call, or the compile jobs and link for a batch. Saving the source edit and running the resulting program were outside it. Each edit introduced a new value, so an earlier executable for the same source text could not supply the answer. I rotated compiler order. Seven edits per Lua, zlib and Box2D row, three per SQLite row. I refreshed the Clang caller object before switching from the SQLite caller series to the amalgamation series.
- I used `--time=json` on the separate source driver for counts. I left timing flags **off** on the ordinary `--cache` commands because [the stock cache key check](https://github.com/rysana-os/ftlc/blob/0.4.28/src/driver/main.cpp#L3491-L3498) disables result caching with either timing flag. Ordinary cache statistics showed hits on unchanged requests and misses on these edits.
- The machine was shared. I extended the shorter tests from three to seven samples after seeing scheduling variation and kept the original samples. The separate-build ranges were 14.8–39.1 ms for Lua, 6.5–19.9 ms for the zlib source, 26.5–65.7 ms for its header, 15.2–24.7 ms for Box2D, 13.0–13.7 ms for the SQLite caller and 100.8–101.6 ms for the amalgamation. Small differences deserve little weight.

**First build.** With empty project caches, the first builds in the order Clang / stock FTLC / separate FTLC took 510 / 100 / 69 ms for Lua, 368 / 89 / 44 ms for zlib, 641 / 100 / 119 ms for Box2D and 6,940 / 172 / 179 ms for SQLite. These were single observations with the filesystem cache left alone.

**No change.** On three unchanged invocations per project, separate-build medians ranged from 5.6 to 11.4 ms. They compiled zero inputs and skipped the link. A build system can skip invoking Clang altogether on an unchanged tree, so I excluded that case from the speed ratios.

## Where the rebuild stops

In stock FTLC an ordinary `-c` object carries source and compilation settings for a later whole-program compile. That gives the optimizer visibility across files. The result cache can also return a previously built executable if the recorded inputs still match. When one source changes to a new value, the compiler has to reconstruct the program. In this release the [backend function memoization path](https://github.com/rysana-os/ftlc/blob/0.4.28/src/driver/main.cpp#L3279-L3291) is gated on x86-64. The stock arm64 runs reported zero function-code files.

I used three different points at which work can stop.

1. **Unchanged executable.** If the driver owns every link input, the ordered inputs, dependencies and output identity can establish that the existing executable is current. Return immediately.
2. **Unchanged translation unit.** A translation unit is one source file after preprocessing. Store its optimized machine code with unresolved references. A clean unit skips lexing, parsing, semantic analysis, lowering, optimization and emission. The final link still runs after an edit.
3. **Unchanged function in a large dirty unit.** Run the front end and the optimization passes that can change other functions. Look up individual functions at the point where the remaining work is local. A hit skips the remaining local optimization and AArch64 emission.

For example, the SQLite caller edit takes path 2 for `sqlite3.c`. The amalgamation edit takes path 2 for the caller and path 3 for `sqlite3.c`. The first path applies to an immediate repeat of either command.

### Choosing the work and scheduling it

For a multi-file build, `src/driver/separate.cpp` keeps a directory beside the chosen output, for example `app.ftlc/`. The driver compiles each input independently and stores one object per source path and language. With at least eight source inputs it also makes a shared `runtime.o` containing frequently used out-of-line library helpers and their dependencies. Inline fast paths stay in callers. The linker drops unused helpers. This is why a report of 1/33 refers to source files, even though a runtime object also exists.

The dependency file `deps` stores each observation once, indexed by kind and path. Each object owns a bit set saying which observations it used. On a warm request the driver checks the observations, sets bits for changes and intersects that mask with each object's mask. A header with a thousand readers needs one check for each distinct observation. The cost of the intersection is a scan of packed bytes per object. A very large sparse graph may eventually favor a different representation.

The observations include file contents, search probes, file identity, canonical paths and directory listings. A failed search matters. If `first/pixel.bin` was absent and `second/pixel.bin` supplied a resource, creating the earlier candidate can change the program without touching the old file. The graph also records the produced object, so replacing or losing it invalidates its entry. Where a saved file stamp is usable it avoids reading the contents again. Otherwise the cache checks the contents.

The command key includes the compiler's file identity, working directory, relevant options and build shape. Input order is checked separately for the link. Reordering the same files can require a new link without making their machine code stale. Changing `-j` or the timing display does not invalidate each object. Changing a source's language with `-x` does.

- **One dirty input** gets the compiler's worker pool. The driver prefetches previously verified header reads, then records what the new compilation actually uses. On a source-only build with the shared runtime and more than one worker, another thread loads unchanged objects and starts resolving public names. The new object fills its original slot when ready.
- **Several dirty inputs** run in bounded child processes. Each gets private parser arenas and identifier tables. Spare workers can go to a dominant large file in a small batch. The parent collects dependency records after successful compilation. The dependency-scan threads finish before the fork.
- **One source with a closed link** uses the ordinary whole-program optimizer. Its executable can be reused, and a sufficiently large source can use the function cache. An explicit `-c` still produces a relocatable object. An external object or archive requires a link even when all source inputs are clean.

On disk the object directories, including `deps`, occupied about 0.94 MB for Lua, 0.30 MB for zlib, 0.65 MB for Box2D and 1.70 MB for SQLite, measured by file lengths. SQLite also used about 1.46 MB in the separate function cache. The object directories belong to the output. The global cache budget does not bound them.

## From a translation unit to a Mach-O executable

I put the object boundary at FTLC's `LinkImage`, where the AArch64 backend already has instruction bytes and relocation records. Branches inside a function can be fixed locally. Calls to other functions, addresses of data, thread-local offsets and pointers embedded in constant objects may still depend on the final layout. Keeping these unresolved lets the linker move a function without recompiling its callers.

`src/os/macos/native.cpp` writes a private format, `FTLC-A04`. A symbol describes a range of code or data, its alignment and flags, and a range of outgoing references. A reference records where to apply the fixup, its kind, the target and an addend. Initializers also carry priorities. The writer emits public definitions that another unit might need and follows references to private data. A saved object contains enough information to link after the source has gone away.

On disk the payload sits in an `LC_NOTE` inside a Mach-O `MH_OBJECT` container. That lets Apple's `ar` and `ranlib` retain it. **Only the patched FTLC linker understands the payload.** It does not expose a system object ABI for linking with Clang objects or Apple's `ld`.

The linker works in three passes.

1. Select the needed archive members by following symbol requests. A project's definition can satisfy a request even when FTLC has a bundled fallback. Bind public names in this order of preference — strong definition, coalescible definition, library fallback, unresolved reference. Two strong definitions are an error. For equal weak definitions the earlier link input wins, even if the background reader reached it later.
2. Start at the process entry, ordered initializers and exports. Give a body a position when first reached, then follow its relocations. Dead bodies do not pull in their dependencies. Initializers with equal priorities retain link order. Resolve internal AArch64 direct calls once both text positions are known.
3. Hand the remaining data, import, thread-local and address fixups to FTLC's existing Mach-O writer. An address-taken function resolves to code or an import stub. Adjacent page and low-offset fixups can travel as one record. The writer lays out and signs the new image, using the system digest implementation on macOS.

This is still a full link of the reachable program after a change. The linker writes a new executable. The background reader overlaps compilation, so the reported `load` time measures **remaining** loading work.

For example, the 16.34 ms Box2D edit spent 2.51 ms checking dependencies, 9.17 ms compiling while reading the other objects, 0.10 ms finishing the load and 0.52 ms linking and publishing the graph. That accounts for 12.30 ms inside the driver. Roughly 4 ms fell outside that timer, including process startup and shutdown. Timing just the compiler phases would miss a quarter of the wait.

### Which assumptions change across object boundaries?

The main engineering cost was deciding what an independently optimized caller is allowed to assume. A faster file reader would leave all of these problems intact.

- **C++ identity.** A parser-local number is meaningless to a second parser. `Parser::linkage` and `Parser::object_key` in `src/front/parser.cpp` classify entities early enough for template arguments. Two private callbacks defined by the same header can own different specializations. Two uses of an external inline specialization must share the same local static and initialization guard. The owner and local ordinal identify a closure or local class. Giving every symbol a file prefix would break the second case.
- **Calls and dispatch.** A closed program can number callback targets and generate a switch. Separately compiled code needs relocatable function addresses and virtual table entries. Both paths use the same override and return-adjustment rules. A cached caller may still use the original aggregate argument and result convention. Optimizations that change both ends of a call therefore stay private to cases where both ends are known.
- **Runtime replacements.** A weak fallback in the object is insufficient if an optimizer has already folded the call or inferred its side effects from the wrong implementation. For a replaceable function the caller sees an opaque declaration. The fallback stays available to the linker. The unit supplying a replacement allocator can also supply the helpers that understand its heap. This matters even for an apparently ordinary vector growth operation.
- **Lifetime and exceptions.** Startup uses an ordered list. Static and thread-local destructors register after successful construction and drain on the appropriate lifetime boundary. Exception type identities come from coalesced symbols in the linked image. An unresolved C-linkage declaration can refer to a C++ definition that throws. A caller must preserve that possibility unless it has a stronger contract.

These are reasons to share the language rules between modes, while allowing different representations where the visibility of the program actually differs.

## Inside a large changed file

The function cache uses the existing optimizer handoff in `src/ir/pipeline.cpp`. For optimized builds, the compiler first performs early cleanup, computes effects, inlines calls, propagates constant arguments and settles argument and result conventions. It looks for saved code before the remaining per-function optimization passes. A change to an inlined callee is already visible in its caller at that point.

A key made only from the function's source would miss several inputs. For example, `return table[0];` can compile to an immediate even if the function itself never changes. The key in `src/backend/code_key.h` includes the intermediate representation, relevant target and optimizer options, callee facts, runtime helpers and the graph of initializers that can be folded. Large immutable tables contribute their contents once per module. The traversal assigns a reference number before following an initializer's edges, which also handles cycles.

The AArch64 entry contains the instructions, local constants, data fixups and call fixups. References use first-use ordinals. On a hit, the corresponding list in the current module supplies the real targets. A function can therefore move in the file or refer to a renumbered global. Where a relocation cannot be expressed with those references the backend skips storing that result.

The driver enables this for a physical input file of **at least 4 MiB** at full or size optimization, without debug information. This threshold avoids paying for keys and pack I/O on ordinary small edits. It uses the file size before preprocessing, so an include-heavy 4 KB unity driver does not qualify just because its expanded program is large. Both source links and explicit `--separate -c` use this code. Function packs live under `FTLC_CACHE_DIR`. Their hit counters cover eligible functions only.

### Isolating the function cache on SQLite

I left the caller object and dependency graph in place and changed only `sqlite3_libversion_number()` in the amalgamation. For three edits I used an existing function pack. For three others I pointed `FTLC_CACHE_DIR` at a fresh empty directory per run. Both groups used `--separate --time` and rebuilt exactly one of two files. Turning off all caching would also have discarded the caller reuse and answered a different question.

- **Empty pack** took 170.6 ms median wall time. It generated 1,629 eligible functions. Median optimization and generation time was 103.0 ms.
- **Warm pack** took 105.9 ms. It reused 1,628 functions and generated one. Optimization and generation fell to 41.1 ms.
- With a warm pack, lexing and preprocessing still took about 19.5 ms, parsing and semantic analysis 29.0 ms, and lowering 3.8 ms. The remainder includes the early optimization passes, key construction, code import, object writing, dependency checks and the link. The final link itself took about 1.3 ms.

That saves about **65 ms** on the wall clock. Reusing almost every eligible function still leaves roughly 52 ms of front-end and lowering work, plus interprocedural optimization. These phase medians come from a separate controlled run, so they need not add up to the main table's median.

I also ran the standalone SQLite script below later on the same shared Mac. Those three amalgamation edits took 145–158 ms with the same 1,628 hits and one miss. The count tells you which work the compiler skipped. It does not predict a fixed wall time.

## Unity builds and the optional live session

A unity build can have one source for the entire program. To shorten a body edit further, `--live=path` keeps a completed parse for one C or C++ input. The selected path can be an included implementation file. The editor saves the file, writes a newline to the compiler's stdin and waits for `ftlc: 0` on stdout. EOF closes the session. A successful response means a new executable is ready.

The first compilation records eligible body ranges and their macro environment. Two workers fork from the same parsed state. One emits the original editable functions as weak definitions and records direct caller edges before inlining. The other emits the base, including process startup and global storage. A shared buffer holds the two objects. The parser process stays at its checkpoint. Each subsequent request runs in a child so failed parses and optimizer mutations do not require undoing changes to the saved syntax tree.

The update compares the source slices between bodies with the original snapshot, reparses modified bodies through FTLC's lazy body parser, and follows caller edges transitively. A caller could contain the old callee's inlined code or constant result. Strong replacements for the affected functions win over the original weak definitions when the base, update and original objects are linked together. Comparing with the original snapshot also lets a later edit revert a previous one.

A changed dependency, a declaration change or a new call target that the base cannot supply can require a refresh. The implementation is conservative about directives, exceptions, coroutines and bodies that create new declarations. Only eligible functions in the selected file participate. The CLI currently requires `-w` and a single source, without debug information or extra outputs. The implementation is in `src/driver/incremental.cpp` and `src/front/incremental.cpp`.

**SQLite unity build.** I included `sqlite3.c` and the small caller in one source and selected the caller with `--live`. The first response took 174 ms. The same three query edits as in the table took 7.59, 6.58 and 6.80 ms, including the link. Ordinary stock FTLC on this unity input took 165.6 ms median per edit. Every edited executable returned the expected row count and sum.

**FTLC compiling FTLC.** I used the 0.4.28 `src/unity.cpp` and its generated library image. I selected `src/ir/print.cpp` and changed `op_name` to display `Op::Ret` as `Return1`, `Return2` and `Return3`. Each resulting compiler printed the requested spelling in `--emit-ir` for a C program and compiled that program to a working executable.

The first live response took 2.00 s. The three body edits took **58.7, 64.8 and 70.0 ms**. Stock FTLC with `--cache` took 1.76 s median. Fresh-process `--separate` took 1.72 s. The top-level source is just 3,802 bytes of includes. It is one unit, and it falls below the function-cache threshold.

A different edit changed the `"func %s("` output label inside the larger `print` function. Another format string in that body contains a literal `#`. The current body scan treats any such character as a possible directive. It refreshed the entire program and took **1.82 s** median. Recognizing actual preprocessing directives in the scanner would avoid this particular refresh.

The live numbers measure request to response with a process already running. All results in the main comparison use fresh processes. These are build latencies. They say nothing about the runtime speed of the resulting applications.

## Trying the patch

Use the [0.4.28 source tree](https://github.com/rysana-os/ftlc/tree/0.4.28) on an Apple silicon Mac. Save the raw companion patch beside the checkout. The commands below run from the source root in a POSIX shell with a working arm64 macOS FTLC 0.4.28 on `PATH`. Both builds use the release's [source build procedure](https://github.com/rysana-os/ftlc/blob/0.4.28/docs/build.md) with the macOS target selected explicitly.

```sh
set -eu
git apply --check ../ftlc-incremental-0.4.28.patch
git apply ../ftlc-incremental-0.4.28.patch
(
    export FTLC_NOCACHE=1
    mkdir -p build/gen
    ftlc -std=c++23 -O3 -j8 src/tools/mkembed.cpp -o build/mkembed
    build/mkembed src build/gen a64-macos
    compile_ftlc() {
        "$1" -std=c++23 -O3 -j8 -DFTL_ARCH_A64 -DFTL_OS_MACOS -Isrc -Ibuild/gen "$2" -o "$3"
    }
    compile_ftlc ftlc src/tools/mkimage.cpp build/mkimage
    build/mkimage build/gen/libimage.bin build/gen/libimage_embed.cpp
    compile_ftlc ftlc src/unity.cpp build/stage1
    compile_ftlc build/stage1 src/unity.cpp build/ftlc
)
python3 -B tests/separate.py build/ftlc
export F="$PWD/build/ftlc"
```

The patch applied cleanly to the tag and all 31 groups in `tests/separate.py` passed with the rebuilt compiler on this machine. These exercise observable program results, including callback identity, virtual dispatch, exceptions, startup, thread exit, library replacement, archive selection, resource invalidation, large-file reuse and recovery after an invalid live edit.

For a project with several sources, run the same command after each edit. Keep the output name stable.

```sh
"$F" --separate -O3 -j8 --time=json main.cpp physics.cpp sound.c -o app
```

The source-link JSON reports `compiled`, `inputs` and seconds in `scan`, `compile`, `load`, `link` and `total`. One changed large file can also report `functions_reused` and `functions_generated`. External wall time includes work outside these counters. Use plain `--time` for detailed phases on a single changed input.

For Make, Ninja or CMake, let the build system select dirty sources and use `--separate` on **both** compilation and linking. These commands build the SQLite example below through a static archive.

```sh
"$F" --separate -O3 -j8 -std=gnu11 -DNDEBUG -DSQLITE_OMIT_LOAD_EXTENSION -DSQLITE_THREADSAFE=0 -c sqlite3.c -o sqlite3.o
ar rcs libsqlite.a sqlite3.o
"$F" --separate -O3 -j8 -std=gnu11 -DNDEBUG -c exercise.c -o exercise.o
"$F" --separate -O3 exercise.o libsqlite.a -o query
./query
```

Use a fresh CMake build directory and set `"-DCMAKE_C_COMPILER=ftlc;--separate"` and `"-DCMAKE_CXX_COMPILER=ftlc;--separate"` with the patched compiler on `PATH`. Manually managed objects and archives must be rebuilt together on a compiler upgrade. The source driver checks its own graph automatically. An archive member that only registers a constructor may have no symbol requesting it. Pass that object directly if it must run.

### Scope of the diff

The patch contains 61 changed files, 5,230 added lines and 1,173 removed lines against 0.4.28. Of those, 1,232 added lines are tests. The 58 files under `src/` account for 3,912 additions and 1,172 deletions. This is the complete source delta used here. It includes shared front-end, optimizer and runtime fixes, the optional live session and changes to ordinary builds such as header macro replay. It excludes local investigations, benchmark trees, binaries and issue drafts.

The new drivers target **arm64 macOS**. The patch also touches code shared with other targets, including the x86-64 function key and Linux thread cleanup. I did not validate the full patch on a native Linux host. The private object format has no compatibility guarantee across releases. Assembly inputs, arbitrary system objects, PGO and plugins are outside the supported separate workflow. Debug builds preserve names with limited debug information. Separately optimized units lose cross-unit inlining. I would keep the whole-program mode for release builds until the application's runtime has been measured both ways.

## Reproducing the edits

Here are the source selections and the checks I used. The two small custom drivers are included below. In each series I started with the original text, warmed the build with an unchanged command, and then changed the constant or string to a different value on each iteration. A revert to already cached source text measures a different workload.

- [Lua 5.4.8](https://www.lua.org/ftp/lua-5.4.8.tar.gz). Build every `src/*.c` except `luac.c`, including the interpreter `lua.c`, with `-lm`. In the integer branch of `math_abs` in `lmathlib.c`, push `n + k` with `k` replaced by a literal from 1 through 7. Run the interpreter with `-E -e 'local a={3,1,2}; table.sort(a); assert(table.concat(a,",")=="1,2,3"); print(math.abs(-7))'`. It must print 8 through 14 in sequence.
- [zlib 1.3.1](https://github.com/madler/zlib/releases/tag/v1.3.1). Build the 15 root-level C files plus `test/example.c` with `-DHAVE_UNISTD_H` and the project root on the include path. In `zutil.c` return `flags + k` from `zlibCompileFlags`, using 1 through 7. Separately append each digit to the original `ZLIB_VERSION` string in `zlib.h`. Check the printed flags and version, run through the dictionary test and require exit status zero. The test writes `foo.gz` in the working directory.
- [Box2D 2.4.1](https://github.com/erincatto/box2d/releases/tag/v2.4.1). Compile all 45 `.cpp` files under `src` plus the driver below with `include` and `src` on the include path. After `b2Timer stepTimer;` in `b2World::Step`, multiply `dt` by `0.99f`, then `0.98f` down to `0.93f` on successive edits. The tracked body's height at step 60 must agree within 0.001 with `16 - 10 * dt * dt * (60 * 61 / 2)` for the edited step size. At step 300 there must be 12 contacts and a resting height between 0.4 and 0.5.
- [SQLite 3.46.1](https://www.sqlite.org/releaselog/3_46_1.html). Use [the amalgamation](https://www.sqlite.org/2024/sqlite-amalgamation-3460100.zip) with `-DSQLITE_OMIT_LOAD_EXTENSION -DSQLITE_THREADSAFE=0`. First change the query divisor from 3 to 4, 5 and 6. Keep 6 for the next series. In `sqlite3.c` change the return expression of `sqlite3_libversion_number` to `SQLITE_VERSION_NUMBER + 1`, then `+ 2` and `+ 3`. For divisor 3 the join returns 1,666 rows and a sum of 13,884,721,389. For divisor 6 the results are 833 and 6,948,609,444. The reported version number must advance from 3046001 to 3046004. The version string stays the same.

<details>
<summary>SQLite caller, exact build commands and a small timing loop</summary>

Save as `exercise.c` next to `sqlite3.c` and `sqlite3.h` in a fresh copy.

```c
#include "sqlite3.h"
#include <stdio.h>
static int row(void *unused, int count, char **values, char **names) {
  for (int i=0; i<count; ++i) printf("%s=%s\n", names[i], values[i]);
  return 0;
}
int main(void) {
  sqlite3 *db;
  char *err=0;
  if (sqlite3_open(":memory:", &db)) return 1;
  const char *sql="CREATE TABLE triples(x INTEGER PRIMARY KEY,v TEXT);"
    "WITH RECURSIVE seq(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM seq WHERE x<5000)"
    "INSERT INTO triples SELECT x,printf('%04d',x) FROM seq;"
    "CREATE INDEX seek ON triples(v);"
    "SELECT count(*) AS rows,sum(a.x*b.x) AS total FROM triples a JOIN triples b ON a.v=b.v WHERE a.x%3=0;";
  int rc=sqlite3_exec(db,sql,row,0,&err);
  printf("SQLite %s, status=%d\n",sqlite3_libversion(),rc);
  if (rc) fprintf(stderr,"%s\n",err);
  printf("version=%d\n",sqlite3_libversion_number());
  sqlite3_close(db);
  return rc;
}
```

With `F` exported as the absolute path of the patched compiler, run the following Python 3 script from the amalgamation directory. It changes only temporary copies under the current directory. The loop prints process wall time followed by the driver's counters and checks the output of each executable.

```python
from pathlib import Path
import os, shutil, subprocess, tempfile, time

with tempfile.TemporaryDirectory(dir=".") as scratch:
    work = Path(scratch).resolve()
    for name in ("sqlite3.c", "sqlite3.h", "exercise.c"):
        shutil.copyfile(name, work / name)
    db, caller = work / "sqlite3.c", work / "exercise.c"
    env = dict(os.environ, FTLC_CACHE_DIR=str(work / "packs"))
    env.pop("FTLC_NOCACHE", None)
    args = [env["F"], "--separate", "--time=json", "-j8", "-O3", "-w",
            "-DNDEBUG", "-std=gnu11", "-DSQLITE_OMIT_LOAD_EXTENSION",
            "-DSQLITE_THREADSAFE=0", db, caller, "-o", work / "query"]

    def build(divisor, delta):
        start = time.perf_counter()
        result = subprocess.run(args, cwd=work, env=env, check=True,
                                stderr=subprocess.PIPE, text=True)
        elapsed = (time.perf_counter() - start) * 1000
        output = subprocess.check_output([work / "query"], cwd=work, text=True)
        total = sum(i*i for i in range(divisor, 5001, divisor))
        assert f"rows={5000 // divisor}\n" in output and f"total={total}\n" in output
        assert f"version={3046001 + delta}\n" in output and "status=0" in output
        print(f"{elapsed:.1f} ms", result.stderr.strip())

    build(3, 0)
    build(3, 0)
    query = caller.read_text()
    for d in (4, 5, 6):
        caller.write_text(query.replace("a.x%3=0", f"a.x%{d}=0"))
        build(d, 0)
    original = db.read_text()
    for k in (1, 2, 3):
        db.write_text(original.replace("return SQLITE_VERSION_NUMBER;",
                                       f"return SQLITE_VERSION_NUMBER + {k};", 1))
        build(6, k)
```

For the ordinary control, use `--cache` in place of `--separate` and omit `--time=json`. For a live session, make a `unity.c` containing only `#include "sqlite3.c"` followed by `#include "exercise.c"` on the next line, then run

```sh
"$F" -j8 -O3 -w -DNDEBUG -std=gnu11 -DSQLITE_OMIT_LOAD_EXTENSION -DSQLITE_THREADSAFE=0 --live="$PWD/exercise.c" "$PWD/unity.c" -o query
```

Wait for the first `ftlc: 0`, edit `exercise.c` in another terminal, press Enter in the compiler terminal, wait for the next status and run `./query`. Send EOF to close the compiler.

</details>

<details>
<summary>Box2D simulation driver</summary>

Save as `sim.cpp` in the Box2D source root.

```cpp
#include "box2d/box2d.h"
#include <cstdio>
struct Count : b2ContactListener {
    int total = 0;
    void BeginContact(b2Contact*) override { ++total; }
};
int main() {
    Count contacts;
    b2World world({0.f, -10.f});
    world.SetContactListener(&contacts);
    b2BodyDef base;
    base.position.Set(0, -1);
    b2PolygonShape ground;
    ground.SetAsBox(30, 1);
    world.CreateBody(&base)->CreateFixture(&ground, 0);
    b2BodyDef box;
    box.type = b2_dynamicBody;
    b2PolygonShape shape;
    shape.SetAsBox(.45f, .45f);
    b2Body* tracked = nullptr;
    for (int i = 0; i < 12; ++i) {
        box.position.Set(-11 + 2*i, 5 + i);
        tracked = world.CreateBody(&box);
        tracked->CreateFixture(&shape, 1);
    }
    for (int i = 1; i <= 300; ++i) {
        world.Step(1.f / 60, 8, 3);
        if (i == 60 || i == 100 || i == 300)
            std::printf("%d total=%d y=%.3f\n", i, contacts.total, tracked->GetPosition().y);
    }
    return contacts.total != 12 || tracked->GetPosition().y < .4f || tracked->GetPosition().y > .5f;
}
```

```sh
"$F" --separate -O3 -w -j8 -DNDEBUG -std=c++17 -I"$PWD/include" -I"$PWD/src" "$PWD"/src/*/*.cpp "$PWD/sim.cpp" --time=json -o sim
./sim
```

</details>

## What I would take upstream first

I would start with the per-file object boundary, the shared linkage rules it needs, and the dependency graph. That is the part that makes a small caller edit independent of the size of an unchanged library. The post-inlining function cache can be evaluated separately on amalgamations. The live checkpoint is useful for unity builds, but it has a different interface and a narrower set of eligible edits.

For the next latency improvement I would measure how much of a changed file's preamble can be reused with its macro environment, include decisions and source locations intact. On the SQLite measurements, even eliminating the final link would save only about a millisecond. Avoiding part of the 50 ms spent getting back to the same intermediate representation has more room to help.
