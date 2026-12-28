# friends.py N: N classes, each with a private member and a friend operator== that reads it, all of one name
import sys
n=int(sys.argv[1]); o=[]
for i in range(n): o+=[f'class K{i} {{ int a = {i}, b = 1; friend bool operator==(const K{i} &x, const K{i} &y) {{ return x.a == y.a && x.b == y.b; }} }};']
open('a.cpp','w').write('\n'.join(o+['int main() { int r = 0;']+[f'  {{ K{i} x, y; r += x == y; }}' for i in range(n)]+[f'  return r != {n}; }}'])+'\n')
