# Our fix for #119: the fault and the correction (2026-12-29)

ftlc 0.5.5 on x86-64 Linux, the machine of the main page. "Released" is 0.5.5 as published. "First version" is the fix
we published until today ([`../patches/issue-119-first-version.patch`](../patches/issue-119-first-version.patch), 14
lines). "Corrected" is [`../patches/issue-119.patch`](../patches/issue-119.patch) (+39 -16 lines in two files), which
is now in the three 0.5.5 patches of the kit.

## In short

- **The first version rejected valid programs that the released compiler builds.** Smallest example:
  [`../regressions/our-119-part-rejects`](../regressions/our-119-part-rejects/). It passed every check we had: the
  Widgets program, the QtCore tests, the application and its tests, and three generators of small programs.
- **The corrected version drops those 14 lines.** It changes the end-of-file clean-up that #1090 describes and widens
  the compiler's own search for an earlier declaration. It also repairs the example of #1090.
- **The checks pass with it:** Widgets program 0 errors, 19 QtCore tests, the application's 189 test programs (3,424
  checks), and the older examples and generators give what they gave.
- **It is still not complete.** We wrote a generator for this family of programs. Of 21,240 valid programs with a C
  file in some of the commands, the corrected baseline rejects 3 that the released compiler builds (first version:
  46). Without a C file: 0 of 9,885 (first version: 26).
- **The released compiler rejects about a third of the valid programs this generator writes** (6,735 of 21,240), the
  corrected baseline about 4%. So this is a weak area of 0.5.5 as a whole, not only of our patch.
- **The patches for 0.4.28, 0.5.0 and 0.5.3 still carry the first version.** We did not port the correction back.

## What the corrected part does

| Where | Change |
|---|---|
| `Parser::end_translation_unit`, `src/front/parser.cpp` | A function template declared after functions of the same name shares their list. At the end of the file, the clean-up of the template's table entry now handles only the template's own part of that list and stops at the first function that an earlier entry owns. Before, it cut the shared list down to the hidden friends, and the earlier entry lost its functions (#1090). |
| `Parser::unit_funcs_end`, same file | A file's own functions are taken out of every entry that holds them, template entries included. |
| `Parser::declare_func_impl`, `src/front/sema_overload.cpp` | 0.5.5's own search of the other table entries for an earlier declaration (its fix for #119) now also runs when the newest entry is a template or is in the same namespace. It does not run for a file's own `static` functions, and only when more than one namespace exists (`nss_.size() > 1`). |
| same function | A function found by the second search is recorded as seen by the current file (`note_fn_view`). |
| same function | One branch stored a function pointer in a table entry of a template. It now goes into the template's list. Example of that fault alone, one file: [`examples/used-template`](examples/used-template/), rejected by released 0.5.5. |

The "everything" patch needed one more change of its own: when it restores names for a later pass, a template is joined
to the library's list again. Without it `our-119-part-rejects` failed with the switches on (it did with the first
version too).

## Small examples

Our run, each compiled and run ([`verify/examples.txt`](verify/examples.txt)). "ok" means it builds and gives what GCC
16.2.1 gives.

| Example | Released | First version (baseline) | Corrected (five, baseline, everything off and on) |
|---|---|---|---|
| [`operator-after-local-template`](../regressions/operator-after-local-template/) (Qt's case) | `ambiguous` | ok | ok |
| [`our-119-part-rejects`](../regressions/our-119-part-rejects/) | ok | **`invalid operands`** | ok |
| `examples/k1`, `f.cpp mid.cpp main.cpp` (also with `midf.cpp`, `mid2.cpp`) | ok | **`invalid operands`** | ok |
| `examples/k1`, `f.cpp midh.cpp main.cpp` | `invalid operands` | `invalid operands` | ok |
| `examples/v_l1` (Qt's second message) | `invalid operands` | ok | ok |
| `examples/t1` (#119's example with one more operator) | `ambiguous` | ok | ok |
| `examples/issue119` (the example of #119) | ok | ok | ok |
| `examples/i1090` (the example of #1090) | `invalid operands` | `invalid operands` | ok |
| `examples/used-template` | `invalid operands` | `invalid operands` | ok |

## Generated programs

[`scripts/fuzz_overload_files.py`](scripts/fuzz_overload_files.py) writes programs of two to four files and one or two
headers in which one name (`operator==`, `operator+` or a function) is overloaded in the headers and in the files: free
functions, hidden friends, templates, `using` declarations, an empty `namespace n {}`, file-local templates and `static`
overloads before or after the `#include`, macro differences between the files, the file order varied, and in about 30%
of the programs a C file in the command. Every overload returns its own number and every file calls what it sees.
`g++ -pedantic-errors` decides which programs are valid and what they must print. A program counts as wrong when the
compiler rejects it or it prints something else; every wrong result here is a rejection.

Our runs, compilers built by the kit ([`verify/`](verify/)). Each cell: programs wrong / of those, programs that the
released compiler gets right.

| Run (valid programs) | Released | First version, baseline | Corrected, five fixes | Corrected, baseline |
|---|---|---|---|---|
| seed 1 (1,475) | 470 | 324 / 4 | 61 / 0 | 60 / 0 |
| seed 2 (9,888) | 3,136 | 2,240 / 16 | 409 / 2 | 407 / 2 |
| seed 5 (9,877) | 3,129 | 2,329 / 26 | 440 / 1 | 440 / 1 |
| seed 4 (9,879) | 3,150 | not run | 446 / 1 | not run |
| **seeds 1, 2 and 5 together (21,240)** | **6,735 (32%)** | **4,893 / 46** | **910 / 3** | **907 / 3** |
| seed 3, never a C file (9,885) | 3,051 | 2,299 / 26 | 309 / 0 | 308 / 0 |

The agent that wrote the correction ran more seeds ([`raw/`](raw/), summary in
[`AGENT-RESULT.md`](AGENT-RESULT.md)): four runs of 5,000 programs gave the corrected baseline 1, 1, 1 and 0 programs
that the released compiler gets right.

With the switches of the "everything" compiler on, this family is weaker, as it was before: seed 1, 1,475 valid programs, each compiler limited to 3 GB
([`verify/gen-k3-seed1-onlim.txt`](verify/gen-k3-seed1-onlim.txt)): the first version rejects 371, of which 51 are
programs the released compiler builds; the corrected one rejects 102, of which 32. **On a few of these programs the
compiler with the switches on does not stop and takes memory without end** (13 GB after 16 s in one case; 6 programs end
with "out of memory" under the limit and 2 are stopped after 20 s). The first version does the same. Not reduced.

## The programs that are still lost

Reduced ones are in [`left/`](left/) (the file `order` in each folder gives the command line).

- **`left/masked-*` (seven):** the released compiler builds these only because of the clean-up fault. Each has a
  file-local template of the same name that has nothing to do with the failing call. With that template removed, the
  released compiler rejects the program with the same message (checked for all seven). The faults behind them:
  - `cannot convert 'S01' to 'S00'`: a hidden friend is not found when its header also has a `static` function of the
    same name. Present in 0.4.28 to 0.5.5. Filed as #1179.
  - `call to ... is ambiguous`: another case of #116 (a header with `static` overloads, read with different macros,
    with a C file in the command) that neither 0.5.5 nor our two parts for #116 cover.
  - `invalid operands` (`masked-41-976`): not looked into.
- **`left/regression-11-6517`:** a real loss. The released compiler builds it with and without the template. It
  builds when the change to `unit_funcs_end` is left out, but then other generated programs fail.
- **`left/1-*`, `left/oldbase-*`:** rejected by the released compiler too.

## What else we tried

Two further changes, each one line, that treat a `static` function of a header as the header's and not the file's
(`!in_group_header(...)`, as the rest of the parser does). Results with the five fixes, each cell wrong / right with
released ([`verify/cand-seed1.txt`](verify/cand-seed1.txt), `cand-seed2.txt`, `cand-seed4.txt`):

| | seed 1 (1,475) | seed 2 (9,888) | seed 4 (9,879) |
|---|---|---|---|
| Corrected, as published | 61 / 0 | 409 / 2 | 446 / 1 |
| plus the line in the search | 51 / 0 | 365 / 3 | 394 / 3 |
| plus both lines | 47 / 2 | 318 / 6 | not run |
| only the wider search, no clean-up change | 275 / 0 | 1,965 / 2 | 1,988 / 3 |

No variant reached zero. We kept the published one because it loses the fewest programs that the released compiler
builds.

## Checks with the corrected compilers

Compilers built by `kit/build_compilers.sh` from the released 0.5.5 source; they are byte for byte the compilers of
the agent's session. Our run, one build each ([`verify/`](verify/)); the agent's session ran the same checks with the
same results ([`AGENT-RESULT.md`](AGENT-RESULT.md)).

| Check | Result |
|---|---|
| Widgets program, five fixes | 0 errors, the two expected lines, 92.4 s, 8.87 GiB |
| Widgets program, baseline | 0 errors, the two expected lines, 88.9 s, 6.48 GiB |
| Widgets program, baseline with the loop fix (`scanfix`) | 0 errors, the two expected lines, 58.3 s, 6.51 GiB |
| Widgets program, everything, switches off | 0 errors, the two expected lines, 58.0 s, 6.52 GiB; the program is byte-identical to the baseline's |
| Widgets program, everything, switches on | 0 errors, the two expected lines, 13.5 s, 3.79 GiB |
| Application's tests, baseline | 189 of 189 programs, 3,424 checks; build 155.8 s, 11.16 GiB |
| Application's tests, everything on | 189 of 189 programs, 3,424 checks; build 23.7 s, 5.98 GiB |
| Whole application, everything on | builds, 39.4 s, 9.74 GiB, 404.5 x 10^9 instructions (first version: 404.4) |
| Start of the application without network, everything on | runs until stopped after 10 s; the screenshot of the first window is the same file as with the first version |
| All our issue examples, first-version baseline against corrected baseline | 129 same, 0 changed |
| 19 QtCore tests against GCC, baseline | 19 the same, 0 different |
| Three older generators, 1,000 programs each, seed 1 (agent's session only) | same counts as with the first version: baseline 175 / 7 / 0 wrong, everything on 0 / 0 / 0 |

The times are a few seconds higher than in the tables of the 0.5.5 page (baseline 82.6 / 84.4 s there). Other work was
running on the machine for part of this run, and the instruction count of the application build is unchanged, so we
read this as the machine and not as the patch. The agent's session compared first version and corrected baseline side by
side: 84.7 / 85.1 s and 86.4 / 84.7 s.

## Two bugs of the released compiler found on the way

- **#1184, a crash:** released 0.5.0 to 0.5.5 stop with signal 11 on a valid file of seven lines, a function declared
  after a `using` declaration and a function template of the same name
  ([`examples/crash-function-after-using-and-template`](examples/crash-function-after-using-and-template/), with a
  two-line change that we tried). 10 of the 1,475 valid programs of seed 1 crash the released compiler; the four we tried
  build with the change. The corrected part contains it.
- **#1179:** with a C file in the command, a hidden friend is not found when its header has no include guard and also has
  a `static` function of the same name
  ([`examples/friend-not-found-static-same-name`](examples/friend-not-found-static-same-name/)). 0.4.28 to 0.5.5. Not
  fixed by our patches.

## Not done

- A change that loses no program the released compiler builds.
- The correction for 0.4.28, 0.5.0 and 0.5.3.
- ftlc's own tests, other targets.
- New timing tables. Those of the 0.5.5 page were measured with the first version.
- The compiler with the switches on that does not stop on some generated programs.

## Files

| Path | Content |
|---|---|
| [`../patches/issue-119.patch`](../patches/issue-119.patch) | the corrected part, against the released 0.5.5 source |
| [`../patches/issue-119-first-version.patch`](../patches/issue-119-first-version.patch) | the first version, kept so that the fault can be reproduced |
| `scripts/fuzz_overload_files.py` | the generator: `python3 fuzz_overload_files.py <n> <seed> <new folder> "<name> <compiler> [SWITCH=1 ...]"...`; the first compiler is the reference |
| `scripts/` | the other scripts of the agent's session, as they ran |
| `examples/`, `left/` | small examples and reduced generated programs |
| `raw/` | outputs of the agent's session; [`AGENT-RESULT.md`](AGENT-RESULT.md) is its report, unedited except for paths |
| `verify/` | outputs of our own re-run. In `gen-seed1.txt` and `gen-seed2.txt` the column `firstbase` is the corrected baseline as published; `only`, `five` and `base` there are the variant with both extra lines of "What else we tried". In the `cand-*` files `agent5` is the published version with the five fixes, `allb` the one with the line in the search, `c4b` only the wider search |
