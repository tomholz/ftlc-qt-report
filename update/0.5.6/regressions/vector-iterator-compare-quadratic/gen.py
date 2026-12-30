# gen.py N: one file with N element types; each function compares two iterators of its own std::vector
import sys
n = int(sys.argv[1])
print('#include <vector>')
for k in range(n):
    print(f'struct C{k} {{ int a; }};')
    print(f'bool f{k}(std::vector<C{k}>& v) {{ return v.begin() == v.end(); }}')
print('int main() {}')
