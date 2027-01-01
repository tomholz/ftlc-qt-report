# The whole application in five seconds: per-source processes on 24 cores

Measured on 2027-01-01. Part of the [follow-ups](../README.md) to the main report.
Machine: Intel Core Ultra 7 270K Plus (8 P-cores and 16 E-cores, 24 threads), 30 GB, Fedora, Linux 7.3.9.
Compiler: the fork `pakompom/ftlc` as tested in [`../fork/`](../fork/README.md) (commit `13009c1` plus nine fixes, 0.5.1-based), with the prototype of [`../prefix-snapshot/`](../prefix-snapshot/README.md) and the changes of this folder on top. Every run of the fork, and of programs it built, was in a sandbox without network.
Every number here was measured on that machine on that day unless the sentence says otherwise. The desktop was in use, so compared variants were run interleaved.

## The question

ftlc's author wrote that a million lines should take 0.5 to 5 seconds at the speeds he sees, and that
24 Intel cores suit the compiler well. Can this whole build take 5 seconds or less on such a machine?
The build is the application acquisition-qt together with
Qt 6.12.1 and every library under it (OpenSSL, HarfBuzz, FreeType, libjpeg, libpng, SQLite, xkbcommon,
Wayland, sentry and others), all from source, into one static program:

- 2,146 source files (993 C++ sources of the application and Qt, 1,153 sources of the libraries),
  1.87 million lines in the `.c`/`.cpp` files alone;
- another 0.68 million lines in the 3,203 headers that the 993 C++ sources read (headers of the C
  libraries not counted).

## The answer

Build time on all 24 cores, five runs each, nothing cached by the compiler (`FTLC_NOCACHE=1`), files
in the page cache:

| Level | Wall time (range) | Median | CPU time | Program | 189 test commands |
|---|---|---|---|---|---|
| `-O3` (the default) | 5.18 – 5.20 s | 5.19 s | 112.4 s | 48.4 MB | pass, run takes 7.3 s |
| `-Os` | 4.84 – 4.87 s | 4.86 s | 104.5 s | 42.5 MB | pass, run takes 7.1 s |
| `-Odev` (experimental, fork only) | 3.69 – 3.74 s | 3.69 s | 77.0 s | 43.7 MB | pass, run takes 13.7 s |
| `-O0` | 3.62 – 3.65 s | 3.64 s | 75.1 s | 57.3 MB | pass, run takes 23.6 s |

- Unoptimized, the goal is met with room to spare.
- Optimized, `-Os` meets it in all five runs and `-O3` misses it by 0.2 s. The `-Os` program runs
  the tests as fast as the `-O3` program.
- The desktop was in use during the work. A series taken an hour earlier with a browser busy, one
  compiler change before the last, gave 5.30 s for `-O3` and 4.98 s for `-Os` (4.96 – 5.05 s).
  Three `-O3` runs made later with the screen locked took 5.05 – 5.06 s (`raw/thp-final.txt`).
- For comparison, the whole program in one command, same machine, same day: 28.9 s at best, 32 – 35 s
  in the afternoon runs. That is not released ftlc either: released 0.6.1 and 0.6.2 stop on Qt with
  errors (#1670, #1671, #1672, #1999). It is 0.6.1 with those fixes, every speed change of the main
  report switched on, and six edited Qt headers (`--qt-fewer-rereads` in the kit). Of a 32.5 s run, 26 s are lexing and parsing on one
  thread (5.9 s and 20.3 s); optimizing and code generation take 4.3 s on all threads; 83.7 CPU-seconds
  in all. The 5 s build spends more CPU time (112 s) and spreads all of it over the 24 cores.
- ftlc 0.6.2 building itself (370,000 lines, one command) takes 1.57 s and 11.4 CPU-seconds here, of
  which parsing is 0.91 s on one thread; with `-j1` it takes 8.1 s.
- Per million source lines that is 2.8 s at `-O3` and 1.9 s at `-O0`, inside the "0.5 – 5 seconds per
  million lines" range, but only with everything below.

These times are the build step only: compile 1,285 objects and link. Making the unity files and the
prefix headers is a one-time preparation (a few seconds each) and is not in them.

## What it took

None of this is released ftlc. It is the fork (`--separate`: one native object per source, then a
link), the prefix-snapshot prototype on top of it, and the changes here (`patches/five-seconds.patch`).
The item numbers are the order in which the measures were added.

1. **One process per source, forked from a parsed prefix.** A snapshot process parses a prefix header
   once (for example the headers most QtCore sources share) and forks one child per source. The
   child continues the parse with its own source. Same objects as a compile with `-include prefix.h`:
   1,284 of 1,285 objects are byte-identical (the other one contains `__TIME__`), at 122 CPU-seconds
   instead of 176.
2. **One job pool for the whole build.** The build has 36 different sets of compiler options. An
   orchestrator starts all 36 `ftlc --separate` commands at once; they share 24 job slots through a
   pipe (`FTLC_SLOTS`), compile only (`FTLC_SEP_NOLINK`), and one link follows. The link of 1,285
   objects takes 0.14 s.
3. **Heaviest jobs first.** Job order by measured weight. With a wrong order the build was 0.3 s
   slower: the longest single job (a HarfBuzz unity file, 3.2 s) sets a floor.
4. **Unity files.** Qt sources in groups of 16 (two sources excluded), HarfBuzz in groups of 8, the
   application and its libraries in groups of 8 with automatic splitting when a group does not
   compile. On 12 E-cores, Qt unity then application unity: 11.0 s → 10.3 s → 9.5 s.
5. **The compiler built with its own `--pgo-train`** on 8 C++ and 12 C sources of this build: −4%.
6. **Marks made once in the snapshot.** Every child wrote a flag into every function the prefix
   declares (`finish_exceptions`, `object_symbols`), and each write copied a page. The snapshot now
   sets these once and a child writes only where its result differs. Fixed cost of a child after the
   QtWidgets prefix: 51 ms → 26 ms. Whole build: 6.67 s → 5.95 s. All objects stay byte-identical.
7. **Transparent huge pages off for the build** (`prctl(PR_SET_THP_DISABLE)` in the orchestrator):
   user CPU −12%, 5.95 s → 5.7 s. With them on, a six-second build made 15,205 huge-page faults and
   10,028 compaction stalls. Measured again with the final compiler, three interleaved runs each
   (`raw/thp-final.txt`): 5.54 – 5.69 s with huge pages and 5.05 – 5.06 s without, user CPU 98.8 s
   against 91.4 s, and 15,433 – 16,512 huge-page faults and 6,283 – 10,145 compaction stalls per
   build with them, none without. ftlc already has a `SmallPages` guard for small units; here every
   compile is a "small unit" in that sense.
8. **Prefixes for the C libraries too**, one per group of sources with the same leading `#define`s,
   without headers that have no include guard: 846 of the 985 C sources are forked from a snapshot.
9. **The token room is given back.** Every snapshot process zero-filled room for 4 million tokens
   (96 MB) for the source to come, so even a one-header C prefix made a 104 MB process and every
   fork and exit of a child paid for it. Releasing those pages after the fill
   (`madvise(MADV_DONTNEED)`): system time −2.5 s, peak memory −2 GB, wall time −0.2 s.
10. **A child ends without freeing.** Once its object is written a child calls `_exit` from the end
    of `compile()`, as ftlc already does for a whole-program compile. A third of the page faults of
    a small child were in the free functions: system time −2 s, wall time −0.1 s.

    Items 9 and 10 measured together at `-O3`, four interleaved runs each (median wall, CPU, system
    time): neither 5.50 s, 118.2 s, 24.8 s; item 10 only 5.40 s, 115.6 s, 22.9 s; item 9 only
    5.29 s, 114.9 s, 22.1 s; both 5.20 s, 112.7 s, 20.6 s.
11. **`-Os` instead of `-O3`**: 7% less CPU time for a program that is smaller and no slower in the
    tests.

Two safety rules came with the prefixes:

- **A source that does not fit its prefix is compiled without it.** The child's errors go to a file;
  on failure the driver compiles that source alone. 45 C sources take this path (30 fail after
  their prefix, 15 are stopped by the macro check below), and 16 sources in the test build.
- **A macro check.** libjpeg sources write `#define JPEG_INTERNALS` and then include headers the
  prefix has already read, which compiled and then failed at link. The child now fails when a source
  changes a macro before including a prefix file that reads that macro. The check is per file, so it
  raises no false alarm on the C++ side.

## What the measurements say about ftlc

These are the points most likely to be useful upstream, with the numbers behind them.

- **The compiler profile is flat.** Parse and semantic analysis 43%, `IR::optimize` 40%, back end 9%;
  no function above 2% self time. No single hot spot was left to fix; every gain came from doing less
  work per source or from the operating-system side.
- **A fifth of the CPU time is the kernel**: 20 of 112 CPU-seconds, for 10.6 million page faults in
  1,309 processes. At the end of the build, when the small C sources run, half of all busy cores are
  in the kernel.
- **At 24 jobs the build waits for memory.** The E-cores spend 43% of their cycles stalled on loads,
  35% on loads that miss the last-level cache; the P-cores spend 8% of their cycles in page walks.
  Instructions per cycle fall from 1.31 to 0.95 (P) and from 0.99 to 0.81 (E) against a lone compile.
  The same build takes 100 CPU-seconds with 16 jobs and 118 with 24. Wall time is flat from 20 to 28
  jobs. Smaller working sets would pay twice here.
- **Writes into inherited memory are the cost of a forked child.** Items 6 and 9 above were both of
  this kind. Before item 10, a third of the page faults of a small child happened in the free
  functions (`__ftl_vec_free`, `free`, `__ftl_node_free`), that is, while it released blocks it had
  inherited.
- **36% of all page faults are in `memset` and `memcpy`.** The profile could not name their callers.
  The ones seen in single-child profiles are token buffers that grow: ftlc's vector allocates, copies
  and frees rather than extending in place.

## What did not help

- Building the compiler with GCC (the result hangs).
- An allocator that gives nothing back during a compile (no purge of freed blocks above 16 MB, 16
  large blocks kept instead of 2; `patches/allocator-no-gain.patch`): 117.5 against 118.1 CPU-seconds, four
  interleaved runs each. On ftlc 0.6.2 building itself, without the purge: 1.55 s against 1.57 s.
- The fork's `--pgo-train` on itself: the instrumented compiler it builds crashes on the first
  source (also with the fork's unchanged source). The profile-guided compiler is therefore built by
  released 0.5.1.
- Pre-faulting arena chunks (`MADV_POPULATE_WRITE`).
- Unity files of 32 instead of 16.
- Huge pages in the snapshot processes only.
- A separate idle-priority pool for the small C sources.
- More jobs than cores (28, 32).
- Profile-guided training on a larger sample of the real build.
- Normal instead of low process priority.
- Turning huge pages off for a whole-program build. One large process gains from huge pages: ftlc
  0.6.2 building itself takes 1.56 s with them and 1.76 s without (three runs each); on the Qt
  application in one command the difference was inside the noise.

## How it was checked

- The test program of the application, built the same way at each of the four levels:
  189 of 189 test commands pass, 3,424 checks.
- The four programs start on a hidden desktop without network and show the login window; the four
  screenshots are byte-identical.
- Snapshot children against plain `-include` compiles, and each of the later compiler changes
  (marks, token room, exit) against the build without it: 1,284 of 1,285 objects byte-identical; the
  other one contains `__TIME__`.

## Limits

- A fork plus prototypes, not released ftlc.
- Unity builds and prefix headers assume that sources do not disturb each other. The retry rule and
  the macro check catch what we met; they are not a proof.
- For the C prefixes the byte comparison was not done. 242 C objects differ from the objects built
  without a prefix; the differences seen are the numbering of static locals, unused inline functions
  from headers the source itself does not include, and code layout.
- One machine, one application, a warm page cache, build step only.
- `-Odev` exists only in the fork and is marked experimental there.

## What is in this folder

| Path | What |
|---|---|
| `patches/five-seconds.patch` | The compiler changes, 11 files. Applies to the fork as tested in `../fork/` with `../prefix-snapshot/prefix-snapshot.patch` and `test-switches.patch` applied. New switches: `FTLC_SLOTS`, `FTLC_SEP_NOLINK`, `FTLC_PREFIX_C`, `FTLC_PREFIX_RETRY`, `FTLC_PREFIX_TAINT`, `FTLC_PREFIX_SEED`, `FTLC_PREFIX_ROOM_KEEP`, `FTLC_PREFIX_TEARDOWN` |
| `patches/allocator-no-gain.patch` | The allocator change that made no difference |
| `scripts/build/` | `orch.py` (plan, prefix headers for the object groups, the build itself), `unapp.py` and `mkun.sh` (unity files), `mkprefix.py` (prefix headers for the application and Qt), `wt.py` (job weights), `train.sh` and `pgo.sh` (the profile-guided compiler), `stage2plain.sh` (a compiler that runs on its own tree's runtime) |
| `scripts/measure/` | `fq.py` (one run in the sandbox under a memory cap: wall, CPU, peak, busy cores every 0.2 s, optional `perf`), `lim`, `nothp`, `objcmp.py` and `srccmp.py` (object comparison), `cnt.py`, `kidprof.py`, `objstat.py` |
| `scripts/upstream-0.6.2/` | ftlc 0.6.2 building itself in three stages, and the timing of that build |
| `plan/` | The final plan (`specs-ua8d.json`: 36 groups with their options, sources and prefixes), job weights, the main command and its prefix map, every prefix header, the application's unity files |
| `raw/` | Every measurement: `fq-<name>.json` and `.txt` per run. The tables above are `fq-end-*` (final series), `fq-last-*` (earlier series), `fq-abx-*` (items 9 and 10), `fq-alloc-*` (allocator), `fq-trun-*` (tests), `up-*` (one command). `start-screenshot.png` is the program's window |

The build behind the table, with `$W` the sandbox folder and `OL` the level:

```
OL=-O3 FTLC_PREFIX_C=1 NOTHP=1 PIN=0-23 CAP=18G WEIGHTS=$W/orch/wt-ua8.json CMD=$W/un/ua8.json \
  MAINMAP=$W/un/ua8-map2.json python3 scripts/measure/fq.py <name> python3 $W/bin/orch.py build \
  $W/t1/build/ftlc.pgo $W/orch/specs-ua8d.json $W/out/<dir> 24
```

The patches change the fork's source, which is MIT like ftlc. Everything else here is under this repository's MIT licence.
