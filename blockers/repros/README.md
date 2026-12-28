# Reproducers that `../README.md` names by number

All run again on released ftlc 0.4.28 (`FTLC_NOCACHE=1 ftlc -w -std=c++23 <files> -o a && ./a`; C files without `-std`). GCC accepts them, and the program exits 0, unless noted. The first word of a name is our own number, not an issue number.

| Files | Issue | ftlc 0.4.28 |
|---|---|---|
| `16-*` | not filed | no matching constructor for call to 'B(long)' |
| `17-*` | #113 | passes; only the map form in `../README.md` still fails |
| `18-*` | not filed | 'std::is_scoped_enum' does not name a type |
| `20-*` | not filed | expected '(' but found ')' |
| `21-*` | not filed | dereferencing 'void*' |
| `22-*` | not filed | call to 'b' is ambiguous |
| `23-*/` a.cpp b.cpp | not filed | no declaration of 'U' in 'U' matches this definition |
| `24-*` | not filed | compiles; the program crashes (exit 139) |
| `25-*` | not filed | compiles; `clone` gives EINVAL (exit 22) |
| `27-*` | not filed | 'T' does not name a type |
| `29-*/` n_state.cpp n_state2.cpp | not filed | expected ')' but found '::'. Compile only (`-c`); there is no complete program |
| `30-*/` a.cpp b.cpp | not filed | no declaration of '~' in 'D<Pr>' matches this definition |
| `43-*` | not filed | 'Int' is a protected member |
| `51-*/`, `53-*/` | #116, and its second case | ambiguous, but only this way: `ftlc -DFOO -c a.cpp; ftlc -c b.cpp; ftlc -c c.c; ftlc a.o b.o c.o -o out`. With the three sources in one command they pass |
| `55-*/` f.cpp main.cpp | #119 | call to 'operator==' is ambiguous |
| `59-*/` a.cpp b.cpp | #125 | call to deleted copy constructor of 'M' |
| `83-*/` min.cpp | #183 | invalid conversion from 'char' to 'int*' |

`fix.patch` in 51 and 53 are early trials for 0.4.24 (53 still contains debug output); use `../patches/issue-116.patch` and `issue-116c.patch`.
