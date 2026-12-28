# insts.py N: a.cpp and b.cpp share a header with one function template; b.cpp makes N instances of it
import sys
n=int(sys.argv[1])
open('t.h','w').write('#pragma once\ntemplate <int N> int get(int x) { return x + N; }\n')
open('a.cpp','w').write('#include "t.h"\nint a() { return get<1>(1); }\n')
open('b.cpp','w').write('#include "t.h"\nint a();\nint main() { int r = a();\n'+'\n'.join(f'  r += get<{i}>(-{i});' for i in range(n))+'\n  return r != 2; }\n')
