<!-- comment on #393 (preprocessing is quadratic with two or more C++ files). posted on 2026-12-28: https://github.com/rysana-os/ftlc/issues/393#issuecomment-8150607398 -->
This is unchanged on 0.4.28: the last row of the table (16,000 macros, 800 headers) takes 0.63 s and 841 MB with two files, and 0.01 s and 39 MB with one.

Nesting has the same effect as many headers side by side. Here one header with 20,000 macro tests is included through D headers that each include the next one:

```python
# gen.py M D: lib.h tests M macros and is included through D nested headers; a.cpp includes the outermost one
import sys
m, d = int(sys.argv[1]), int(sys.argv[2])
open("lib.h", "w").write("#pragma once\n" + "".join(f"#ifdef OPT_{i}\nint opt_{i};\n#endif\n" for i in range(m)))
for i in range(d):
    open(f"p{i}.h", "w").write("#pragma once\n#include \"" + (f"p{i + 1}.h" if i + 1 < d else "lib.h") + '"\n')
open("a.cpp", "w").write('#include "p0.h"\nint main() { return 0; }\n')
open("b.cpp", "w").write("int b;\n")
```

```
python3 gen.py 20000 160
FTLC_NOCACHE=1 ftlc a.cpp -o a
FTLC_NOCACHE=1 ftlc a.cpp b.cpp -o a
```

Best of 3 runs, and peak memory (maximum resident set size):

| Depth | ftlc, `a.cpp` | ftlc, `a.cpp b.cpp` | `g++ -fsyntax-only a.cpp b.cpp` |
|---|---|---|---|
| 10 | 0.00 s, 39 MB | 0.03 s, 99 MB | 0.01 s, 18 MB |
| 40 | 0.00 s, 39 MB | 0.13 s, 259 MB | 0.01 s, 18 MB |
| 160 | 0.00 s, 41 MB | 0.56 s, 886 MB | 0.01 s, 18 MB |

`b.cpp` contains only `int b;`, so nothing is reused in this example. All of the cost is for a reuse that could come later.

In a Qt Widgets program compiled in one command, `Preprocessor::note_dep` takes 49 to 50% of the reading phase. 33,314 reuses of a header repeat 123.7 million macro tests. (Measured with local fixes, because the release cannot compile it yet.)
