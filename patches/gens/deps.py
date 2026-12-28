# gen.py M H: lib.h tests M macros; H headers include lib.h; a.cpp includes the H headers
import sys
M, H = int(sys.argv[1]), int(sys.argv[2])
o = ['#ifndef LIB_H', '#define LIB_H']
for m in range(M): o += [f'#ifdef OPT_{m}', f'int opt_{m};', '#endif']
open('lib.h', 'w').write('\n'.join(o + ['#endif']) + '\n')
for h in range(H):
    o = [f'#ifndef P{h}_H', f'#define P{h}_H', '#include "lib.h"']
    open(f'p{h}.h', 'w').write('\n'.join(o + [f'int p{h}();', '#endif']) + '\n')
open('a.cpp', 'w').write(''.join(f'#include "p{h}.h"\n' for h in range(H)) + 'int main() { return 0; }\n')
open('b.cpp', 'w').write('int b;\n')
