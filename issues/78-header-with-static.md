# Compile time and memory: one `static` function declaration in a header makes every C++ file read that header again
<!-- first line is the issue title; everything below is the body. posted as #868 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

This is about cost only. The results are correct. ftlc reads a guarded header once and reuses it for the other C++ files, which works very well. A single `static int helper(int);` turns that off for the header, and for every header that includes it.

**Command:**

```
python3 gen.py 400
FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit $?"
python3 gen.py 400 "static int helper(int);"
FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit $?"
```

**Source:** `gen.py FILES [LINE]` writes one header with 2,000 small classes and FILES source files that include it. LINE is put into the header.

```python
# gen.py FILES [LINE]: FILES source files that include one header with 2000 small classes; LINE is put into the header
import sys
nf, line = int(sys.argv[1]), (sys.argv[2:] or [""])[0]
body = "\n".join(f"struct S{i} {{ int a, b; int sum() const {{ return a + b + {i}; }} }};" for i in range(2000))
open("h.h", "w").write(f"#ifndef H_H\n#define H_H\n{line}\n{body}\n#endif\n")
for f in range(nf):
    open(f"u{f}.cpp", "w").write(f'#include "h.h"\nint unit{f}() {{ return S{f}{{0, 0}}.sum(); }}\n')
open("main.cpp", "w").write("".join(f"int unit{f}();\n" for f in range(nf)) + "int main() { return "
    + " + ".join(f"unit{f}()" for f in range(nf)) + f" - {nf * (nf - 1) // 2}; }}\n")
```

**Expected:** A declaration that nothing uses costs almost nothing.

**Got:** `exit 0` both times. Best of 3 runs for ftlc, one for g++ 16.2.1 (one file after the other), and peak memory (maximum resident set size):

| Files | ftlc, no line | ftlc, `static int helper(int);` | g++, `static int helper(int);` |
|---|---|---|---|
| 100 | 0.01 s, 57 MB | 0.09 s, 152 MB | 4.4 s, 43 MB |
| 200 | 0.01 s, 67 MB | 0.16 s, 270 MB | 8.6 s, 43 MB |
| 400 | 0.01 s, 68 MB | 0.30 s, 520 MB | 17.7 s, 43 MB |

ftlc is still much faster than g++. The point is that its time and memory now grow with the number of files.

Other lines in the header, 400 files:

| Line | Time | Memory |
|---|---|---|
| `static int counter;` | 0.31 s | 532 MB |
| `static inline int next() { static int n; return ++n; }` | 0.30 s | 522 MB |
| `static const int limit = 1;` | 0.01 s | 68 MB |
| `static inline int twice(int x) { return 2 * x; }` | 0.01 s | 68 MB |

**Cause**, as far as I can tell from the source (`src/front/preprocess.cpp`): `file_state_of` returns 2 for a header with a `static` declaration that is neither `const` nor a function with a body. `open_read` then sets `kept = false` for this header and for every header that is open around it.

For `static int counter;` there is a good reason, because each file needs its own variable. A function declaration has no state. The two are not easy to tell apart from the tokens alone: `static T x(n);` can be a variable.

**Two possible steps**, neither of which I have tried:

1. Do not count a `static` function declaration when its parameter list shows that it is one, for example `()` or a list that starts with a type keyword.
2. For real state, repeat only the declarations of the header that contains it, and keep the headers around it reusable.

There are wrong-result issues about `static` names in shared headers (#120, #214, #405), so a change here needs care.
