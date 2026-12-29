# gen.py N: writes N C++ files that each include the same header, and main.cpp
import sys
n = int(sys.argv[1])
open('r.h', 'w').write('#ifndef R_H\n#define R_H\nnamespace n { struct S { int x; }; }\n#endif\n')
for i in range(n):
    body = ''.join(f'int g{i}_{k}(int a) {{ n::S s{{a}}; return s.x * {k} + a; }}\n' for k in range(60))
    open(f'f{i}.cpp', 'w').write('#include "r.h"\n' + body)
open('main.cpp', 'w').write('int main() {}\n')
