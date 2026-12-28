# casts.py U K: U files, each stores K functions of its own under another function pointer type and calls them through it
import sys
u,k=int(sys.argv[1]),int(sys.argv[2])
for f in range(u):
    o=['typedef long (*G)(void *);']
    for i in range(k): o+=[f'struct S{f}_{i} {{ int v; }};',f'static long c{f}_{i}(S{f}_{i} *s) {{ return s->v + {i}; }}']
    o+=[f'long u{f}(int j) {{ static const G t[] = {{'+', '.join(f'(G)c{f}_{i}' for i in range(k))+f'}}; int v = 1; return t[j % {k}](&v); }}']
    if f==0: o+=[f'long u{g}(int);' for g in range(1,u)]+['int main(int c, char **) { long r = 0;']+[f'  r += u{g}(c - 1);' for g in range(u)]+[f'  return r != {u}; }}']
    open(f'c{f}.cpp','w').write('\n'.join(o)+'\n')
