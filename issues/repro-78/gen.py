# gen.py FILES [LINE]: FILES source files that include one header with 2000 small classes; LINE is put into the header
import sys
nf, line = int(sys.argv[1]), (sys.argv[2:] or [""])[0]
body = "\n".join(f"struct S{i} {{ int a, b; int sum() const {{ return a + b + {i}; }} }};" for i in range(2000))
open("h.h", "w").write(f"#ifndef H_H\n#define H_H\n{line}\n{body}\n#endif\n")
for f in range(nf):
    open(f"u{f}.cpp", "w").write(f'#include "h.h"\nint unit{f}() {{ return S{f}{{0, 0}}.sum(); }}\n')
open("main.cpp", "w").write("".join(f"int unit{f}();\n" for f in range(nf)) + "int main() { return "
    + " + ".join(f"unit{f}()" for f in range(nf)) + f" - {nf * (nf - 1) // 2}; }}\n")
