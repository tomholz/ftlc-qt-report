# stream.py N M: N classes with a hidden friend operator<<, M uses of it (as QDebug and QDataStream operators in Qt)
import sys
n,m=int(sys.argv[1]),int(sys.argv[2]); o=['struct S { int v; };']
for i in range(n): o+=[f'struct K{i} {{ int a; friend S &operator<<(S &s, const K{i} &k) {{ s.v += k.a; return s; }} }};']
for i in range(m): o+=[f'int f{i}(S &s) {{ K{i%n} x{{{i}}}; s << x << x; return s.v; }}']
open('a.cpp','w').write('\n'.join(o+['int main() { S s{0}; return f1(s) != 2; }'])+'\n')
