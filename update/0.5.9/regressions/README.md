# Small examples for 0.5.9

GCC 16.2.1 builds every one of them. The examples of the issues that were new on 0.5.7 (#1670 to #1673, #1683) are in
[`../../0.5.7/regressions/`](../../0.5.7/regressions/README.md) and give the same results on 0.5.9.

| Folder | Command | Released 0.5.9 | Our baseline | Issue |
|---|---|---|---|---|
| `inline-declared-elsewhere/two/` | `ftlc a.cpp b.cpp -o p && ./p` | `multiple definition of 'f(int)'` (0.5.7: builds) | exits with 5, as with GCC | #1999; `fix.patch` is the change |
| `inline-declared-elsewhere/one/` | the same | the same error, in another place of the compiler | exits with 5 | #1999, second form |

## `per-file-local-types/`

Nine programs of two files that show whether a header's `static` functions, their local classes and lambdas, and its `static` variable
templates belong to each file. Exit codes ([`../scripts/local.sh`](../scripts/local.sh)):

| example | g++ | 0.5.7 | 0.5.9 | baseline | everything, switches off | everything on |
|---|---|---|---|---|---|---|
| fn-address | 0 | 1 | 0 | 0 | 0 | 0 |
| lambda-static-counter | 21 | 21 | 21 | 21 | 21 | 21 |
| macro-lambda | 45 | 45 | 45 | 45 | 45 | 45 |
| macro-local-class | 43 | 43 | 43 | 43 | 43 | 43 |
| static-var-template | 51 | 55 | 51 | 51 | 51 | 51 |
| template-static-per-type | 31 | 34 | 31 | 31 | 31 | 31 |
| type-identity | 0 | 1 | 0 | 0 | 0 | 0 |
| var-template-specialized | 61 | 62 | 61 | 61 | 61 | 61 |
| var-template-two-headers | 27 | 22 | 27 | 27 | 27 | 27 |

Released 0.5.7 differs from GCC in five of the nine, released 0.5.9 in none. "Everything on" is right in all nine only with the two decisions
described in [`../README.md`](../README.md#the-port): it keeps 0.5.8's rule for local classes, and restores `static` variable templates as entries of their own.
