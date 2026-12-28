# headers.py U H: U files that all include the same H guarded headers; each header tests a few macros of config.h and declares a class
import sys
u,h=int(sys.argv[1]),int(sys.argv[2])
open('config.h','w').write('#ifndef CONFIG_H\n#define CONFIG_H\n'+'\n'.join(f'#define HAVE_{i} {i%2}' for i in range(200))+'\n#define API(x) x\n#endif\n')
for i in range(h):
    o=[f'#ifndef H{i}_H',f'#define H{i}_H','#include "config.h"']+([f'#include "h{i-1}.h"'] if i%10 else [])
    o+=[f'#if HAVE_{i%200}',f'#define VAL{i} 1','#else',f'#define VAL{i} 2','#endif',f'class C{i} {{ public:']+[f'  API(inline) int m{j}(int x) const {{ return x * VAL{i} + a{j}; }} int a{j} = {j};' for j in range(20)]+['};','#endif']
    open(f'h{i}.h','w').write('\n'.join(o)+'\n')
inc='\n'.join(f'#include "h{i}.h"' for i in range(h))
for f in range(u):
    o=[inc,f'int u{f}() {{ C{f%h} c; return c.m1(1); }}']
    if f==0: o+=[f'int u{g}();' for g in range(1,u)]+['int main() { int r = 0;']+[f'  r += u{g}();' for g in range(u)]+[f'  return r == 0; }}']
    open(f'f{f}.cpp','w').write('\n'.join(o)+'\n')
