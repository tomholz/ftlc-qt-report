# The fifteen issues on ftlc 0.5.5 (2026-12-29)

State read from GitHub at 14:35 UTC. Eleven were closed by jrysana between 14:07 and 14:13 UTC, each with a comment "Fixed in 0.5.5".

| Issue | GitHub | Result | Evidence (0.5.4 -> 0.5.5) |
|---|---|---|---|
| #51 | open | FIXED | both examples and all 32 names of the table, C and C++; 16 names still failed on 0.5.4 |
| #89 | closed | FIXED | `ambiguous partial specializations` -> exit 0; 15 failing variations all right |
| #116 | open | PARTLY | function case: 15 failing variations all right; operator case (our comment) still `call to 'operator~' is ambiguous`, 6 of 6 variations |
| #118 | closed | FIXED | `'__ftl_gvec' does not name a type` -> exit 0; also the two forms from other people's comments |
| #119 | closed | FIXED | `operator==` ambiguous -> exit 0 |
| #125 | closed | FIXED | deleted copy constructor error -> exit 0; `sizeof` and `.o` forms too |
| #138 | closed | FIXED | `expected 'identifier' but found ';'` -> exit 0; all orders |
| #158 | closed | FIXED | `multiple definition of 'g()'` -> exit 0; the right member is taken if `g` is used |
| #183 | closed | FIXED | `invalid conversion` -> exit 0; `using` last too |
| #202 | closed | FIXED | `token stream capacity exceeded` -> exit 0 for `gen.py` 80, 100, 240 and for one aggregate with 600, 800, 1,000 members |
| #203 | open | NOT FIXED | peak memory unchanged, see below |
| #212 | closed | FIXED | `f` ambiguous -> prints 22 |
| #213 | closed | FIXED | undeclared `l` -> prints 2 |
| #216 | closed | PARTLY | main example 0 -> 5; the "Related" part (reference parameter) still gives 0, and without a warning through `void (*)()`; GCC 5 |
| #409 | open | FIXED | all three examples and every variation as GCC |

## #203, peak memory in MB (KB / 1000), `FTLC_JOBS=1`, highest of three runs

Other builds were running; that affects times, which are not used here.

| Members | 0.4.24 | 0.5.4 | 0.5.5 | issue: 0.4.24 | issue: with our changes |
|---|---|---|---|---|---|
| 20 | 46 | 42 | 41 | 46 | 28 |
| 40 | 136 | 123 | 121 | 133 | 50 |
| 60 | 281 | 256 | 257 | | |
| 80 | 469 | token error (#202) | 435 | 465 | 147 |
| 100 | token error | token error | 666 | | |

`-fsyntax-only` gives nearly the same numbers (80 members: 434 on 0.5.5), so the memory is in the front end.

## Not in the fifteen

- Text 23 is not the second case of #116: it is #120 (closed 2026-12-27 as tracked in #90). Its `static operator==` example still fails on 0.5.5 (`multiple definition`); its unnamed-namespace example works on 0.5.4 and 0.5.5.
- `RENAME_NOREPLACE`, `RENAME_EXCHANGE`, `RENAME_WHITEOUT` are missing from `<stdio.h>` on 0.5.5 (GCC has them). Not in #51's list.
- glaze (local copy), test program with 6 structs of 60 members: 0.5.4 and 0.5.5 stop at two `static_assert`s in `glaze/api/type_support.hpp` (lines 33 and 42, `name_v<int64_t> == name_v<long long>`); GCC compiles and runs it. The `write_json` error that 0.5.4 gave as well is gone. Not reduced.

## Not run

wolfSSL, FreeType, OpenSSL, HarfBuzz and Qt themselves (only the reduced forms); the 12.1 GB program of #158; the 8.6 GB glaze file of #203; `gen.py 400` (stopped at the time limit, no result).
