# swap.py N M: N classes with a hidden friend swap, M unqualified calls of it
import sys
n,m=int(sys.argv[1]),int(sys.argv[2]); o=[]
for i in range(n): o+=[f'struct K{i} {{ int a; friend void swap(K{i} &x, K{i} &y) {{ int t = x.a; x.a = y.a; y.a = t; }} }};']
for i in range(m): o+=[f'int f{i}() {{ K{i%n} x{{1}}, y{{{i}}}; swap(x, y); return x.a; }}']
open('a.cpp','w').write('\n'.join(o+['int main() { return f0() + f1() != 1; }'])+'\n')
