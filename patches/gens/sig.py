# sig.py N: N overloads of one name that also names a function template (as qHash, swap, operator<< are in Qt)
import sys
n=int(sys.argv[1]); o=['template <class T> int h(T *);']
for i in range(n): o+=[f'struct T{i} {{ int v; }};',f'int h(const T{i} &);']
open('a.cpp','w').write('\n'.join(o+['int main() { return 0; }'])+'\n')
