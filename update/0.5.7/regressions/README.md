# Small examples for 0.5.7

Each folder is one program, or the generator of one. GCC 16.2.1 builds every one of them.

| Folder | Command | Released 0.5.7 | Our baseline | Issue |
|---|---|---|---|---|
| `member-body-unnamed-namespace/` | `ftlc a.cpp b.cpp -o p && ./p` | `use of undeclared identifier '(anonymous2)::twice'` | exits with 4, as with GCC | #1670; `fix.patch` is the change |
| `static-function-as-template-argument/` | `ftlc a.cpp b.cpp -o p && ./p` | `no matching function for call to 'g(bool(char))'` | exits with 1, as with GCC | #1671; `fix.patch` |
| `template-named-like-library/` | `ftlc a.cpp b.cpp -o p && ./p` | `redefinition of 'erase'` | exits with 1, as with GCC | #1672; `fix.patch` |
| `using-declaration-unnamed-namespace/` | `ftlc a.cpp b.cpp -o p && ./p` | `call to 'N::(anonymous3)::s1' is ambiguous` | the same error | #1673; no change tried |
| `vector-iterators-many-files/` | `python3 gen.py p 400 20 && ftlc --time -w p/*.cpp -o p/app` | builds; `parse + sema` takes 10 s (0.5.6: 1.8 s, 0.5.5: 0.02 s) | the same: 12 s. With the switches on the unused functions of this example are left out, so that row says nothing | #1683; `fix.patch` helps, `times.txt` has the numbers |
| `baseline-loses/cause-1/` | `ftlc -w main.cpp u2.cpp u1.cpp -o p` | builds | `redefinition of 'eq'` | a fault of our baseline |
| `baseline-loses/cause-2/` | `ftlc -w main.cpp u2.cpp u1.cpp u0.cpp -o p` | builds | `redefinition of 'eq'` | a fault of our baseline |
| `template-in-header-sees-other-files-function/` | `ftlc -w a.cpp b.cpp -o p` and `ftlc -w a.cpp b.cpp c.cpp -o p` | `call to 'operator+' is ambiguous` for both | two files: builds, but not with the switches on (`FTLC_LAZYALL=3`); three files: the same error, and it builds with the switches on | the family of #90 and #1006; not filed |

The two `baseline-loses` programs were reduced from generated ones (`fuzz_overload_files.py` of [`../../0.5.5/fix119/`](../../0.5.5/fix119/README.md), seed 62 without C files) with [`../scripts/reduce_lines.py`](../scripts/reduce_lines.py).
In both, one name (`eq`) is a `static` function in one header, a function template in another, and a template in an unnamed namespace of one source file.
