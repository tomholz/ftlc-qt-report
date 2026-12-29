# Corrected patch for issue #119 (ftlc 0.5.5)

**State: much better than the old part, but requirement 1 is not fully met.** The known faulty cases (`v_nons`, `k1` with `mid.cpp`) build and run, and Qt builds. In large generated runs a few valid programs that released 0.5.5 builds are still rejected. All of those have a C file in the command. Without a C file: 0 of 9,885.

"Released" = 0.5.5 as published. "Old part" / "old baseline" = the patches before this work. "Part alone" = only `issue-119.patch` on clean 0.5.5.

## The change

`patches/issue-119.patch`, 118 lines, two files. The old 14 lines are dropped; Qt does not need them.

- `parser.cpp`, `end_translation_unit`: a template declared after functions shares their list. At the end of a file, the clean-up of a file-local template now handles only the template's own part of that list and stops at the first function that an earlier entry owns. Header functions in the template's own part are kept. `unit_funcs_end` takes a file's functions out of every entry that holds them, template entries included.
- `sema_overload.cpp`, `declare_func_impl`: upstream's own search for an earlier declaration now also runs when the newest entry is a template or belongs to the same namespace. It does not run for a file's own `static` functions, nor when only one namespace is searched. The second search now records the function as seen by the file (`note_fn_view`). One branch stored a function pointer in a template entry; it now stores it in the template's list.

`everything-on-baseline` also needed a change: when names are restored for a later pass, a template is joined to the library's list again. Without it, `v_nons` failed with the switches on (it also failed there with the old "everything").

## Causes

| Case | Cause | Status |
|---|---|---|
| `final`, `v_nons`, #1090 | the clean-up leaves an entry with only `friend` functions as the newest one | traced |
| `t1` | a later operator is put in front of the `using` entry's list, so upstream's namespace test skips the search | traced |
| 122 errors in Widgets with an earlier candidate | the wider search sent a file's `static` functions to an older entry | traced |
| function pointer in a template entry | wrong type stored; `ex/used-template/main.cpp`, one file, is rejected by released 0.5.5 and built by GCC | from the source and an experiment |
| `left/regression-11-6517` | with a C file, header lines count as the file's own, so a header's `static` is removed with the file | inferred |

## Checks (final compilers, `bin/`)

| Check | Result |
|---|---|
| Patches on clean 0.5.5, `patch -p1 -F0` | all four apply, no fuzz, no offset; the rebuilt compilers have the same sha256 as the tested ones |
| Small examples (10) | released fails 5, old part fails 6; part alone, five, baseline, everything off, everything on and GCC: 0 |
| Optional: `k1` with `midh.cpp`, #1090 | both pass with all new compilers |
| `check_issues.py`, old against new baseline | 128 same, 0 changed |
| `check_issues.py`, new baseline against everything on | 125 same, 3 changed (23, 55, 57-memo-nested-include), the same three as before this work |
| Widgets, five | 0 errors, two expected lines, 84.2 s, 8.88 GiB |
| Widgets, baseline | 0 errors, two expected lines, 85.1 s, 6.52 GiB |
| Widgets, everything on | 0 errors, two expected lines, 13.5 s, 3.78 GiB |
| Widgets, everything off | 0 errors, two expected lines, 56.4 s, 6.51 GiB; program byte-identical to the baseline's |
| Application tests, baseline | 189 of 189 programs, 3,424 checks; build 157.2 s, 11.16 GiB |
| Application tests, everything on | 189 of 189 programs, 3,424 checks; build 23.9 s, 5.99 GiB |
| QtCore tests (baseline) | 19 SAME, 0 DIFF |

Existing generators, 1,000 programs, seed 1, number wrong:

| Generator (valid) | released | old baseline | new baseline | everything on | old values (released / baseline / on) |
|---|---|---|---|---|---|
| static (887) | 175 | 175 | 175 | 0 | 175 / 175 / 0 |
| noif0 (889) | 8 | 7 | 7 | 0 | 8 / 7 / 0 |
| templates (1,000) | 58 | 0 | 0 | 0 | 58 / 0 / 0 |

### New generator, `scripts/fuzz_overload_files.py`

Each cell: programs wrong / of these, right with released. Every wrong result is a rejected program; none printed a wrong value.

| Run (valid programs) | released | old part | part alone | old baseline | new five | new baseline |
|---|---|---|---|---|---|---|
| seed 1 (1,475) | 470 | 343 / 4 | 81 / 1 | 324 / 4 | 61 / 0 | 60 / **0** |
| seed 2 (9,888) | 3,136 | 2,333 / 16 | 542 / 8 | 2,240 / 16 | 409 / 2 | 407 / **2** |
| seed 3, no C file (9,885) | 3,051 | 2,300 / 26 | 309 / 0 | 2,299 / 26 | 309 / 0 | 308 / **0** |

Four more runs of 5,000 (seeds 21, 31, 41, 51; `raw/fuzz-6-8.txt`, columns `alone8` and `base8`): new baseline 251/1, 212/1, 221/1, 225/0; part alone 303/1, 276/2, 264/0, 295/0.

## Valid programs that are still wrong

1. **Built by released, rejected now**, all with a C file in the command. Examples: seed 2: 2-2820 and 2-6319 with five and baseline; six more with the part alone. In most of the shrunk ones, released also fails once an unrelated file-local template is removed, so there the template only hid a fault that released has. Not of that kind: `left/regression-11-6517` with all new compilers, and 2-6162 with the part alone. 11-6517, compiled as `c.c u0.cpp u1.cpp main.cpp` (`c.c` holds one unrelated C function):

        // h0.h (with an include guard)
        struct S04 {};
        static inline int operator==(S04, S04) { return 6; }
        // u0.cpp
        struct L00 {};
        int operator==(L00, L00) { return 7; }
        // u1.cpp
        template <class T> struct L10 {};
        template <class T> static int operator==(L10<T>, L10<T>) { return 8; }
        #include "h0.h"
        // main.cpp: includes h0.h and calls S04() == S04(): "invalid operands"

2. **Built by the old baseline, rejected by the new one and by released:** seed 1: 1-13 and 1-845; shrunk: `left/oldbase-1-13`, `left/oldbase-1-845`. Seed 2 has 7 programs that the old baseline built and the new one rejects, including the two in point 1.
3. **Wrong with released too:** the rest, for example a header first read after a file-local function or template of the same name: `left/1-466`, `1-635`, `1-660`, `1-749`.
4. **Everything with the switches on** is weaker on this family, as before. Seed 1, one run with old and new side by side (1,470 valid): old 371 wrong, 51 of them right with released; new 102 wrong, 32 right with released. Four programs are right with the old one and wrong with the new one. Some programs make the compiler hang; 1-1126 hangs with both the old and the new one.

## Not done, and remarks

- The part alone was not used for a Widgets build; the five was.
- Speed of old and new was compared only with the version before the last small change (`raw/before-final/ab.txt`, two rounds): old / new baseline 84.7 / 85.1 s and 86.4 / 84.7 s.
- Valid programs in the side-by-side run: 1,470, not 1,475, because GCC reached the 20 s limit on five while hanging compilers loaded the machine.
- The generator runs had no memory cap. In the seed 1 run two "everything on" compilers ended with signal 9; I infer that memory ran out. The kernel log is not readable for this user, so I could not rule out that another process was killed too.
- `raw/before-final/`, `raw/early/` and `bin-fin6/` belong to earlier versions. `work/` (9.9 GB) can be deleted.

Raw outputs: `raw/patch-check.txt`, `examples.txt`, `issues-*.txt`, `heavy.txt`, `core19.txt`, `app/`, `gen-seed*.txt`, `fuzz-existing.txt`, `fuzz-6-8.txt`, `left.txt`.
