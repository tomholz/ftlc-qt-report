#!/usr/bin/env python3
"""gen.py <files> <functions> <outdir>: <files> sources that include big.h (<functions> small inline functions; it includes small.h). The first source includes small.h itself before that.
small.h has an include guard and one line that decides the case: static/ declares a static function without a body, plain/ an ordinary one."""
import os, sys
n, m, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
for kind, line in ("static", "static void unused_helper();"), ("plain", "void unused_helper();"):
    d = f"{out}/{kind}"; os.makedirs(d, exist_ok=True)
    open(d + "/small.h", "w").write(f"#ifndef SMALL_H\n#define SMALL_H\n{line}\n#endif\n")
    open(d + "/big.h", "w").write('#ifndef BIG_H\n#define BIG_H\n#include "small.h"\n' + "".join(f"struct S{i} {{ int a, b; int sum() const {{ return a + b + {i}; }} }};\ninline int big{i}(int x) {{ return S{i}{{x, x}}.sum(); }}\n" for i in range(m)) + "#endif\n")
    for k in range(n):
        open(f"{d}/u{k}.cpp", "w").write(('#include "small.h"\n' if k == 0 else '') + f'#include "big.h"\nint use{k}(int x) {{ return big{k % m}(x); }}\n')
    open(d + "/main.cpp", "w").write("#include <stdio.h>\n" + "".join(f"int use{k}(int);\n" for k in range(n)) + 'int main() { int s = 0;\n' + "".join(f"s += use{k}({k});\n" for k in range(n)) + 'printf("%d\\n", s); }\n')
