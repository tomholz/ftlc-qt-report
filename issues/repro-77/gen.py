# gen.py D U: an interface with 20 virtual functions and D classes that implement it, split over U files
import sys
D, U, V = int(sys.argv[1]), int(sys.argv[2]), range(20)
h = ['#pragma once', 'struct B {'] + [f'  virtual int f{v}(int) = 0;' for v in V] + ['};']
h += ['inline int all(B &b) { return ' + ' + '.join(f'b.f{v}({v})' for v in V) + '; }']
open('b.h', 'w').write('\n'.join(h) + '\n')
for u in range(U):
    o = ['#include "b.h"']
    for d in range(u, D, U):
        o += [f'struct D{d} : B {{'] + [f'  int f{v}(int x) override {{ return x + {d}; }}' for v in V] + ['};']
    o += [f'int use{u}() {{ int r = 0;'] + [f'  {{ D{d} d; r += all(d); }}' for d in range(u, D, U)] + ['  return r; }']
    if u == 0:
        o += [f'int use{k}();' for k in range(U)] + ['int main() { return (' + ' + '.join(f'use{k}()' for k in range(U)) + ') == 0; }']
    open(f'u{u}.cpp', 'w').write('\n'.join(o) + '\n')
