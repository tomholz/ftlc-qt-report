# gen.py <dir> <files> <types per file>: every file has its own element types; each function compares two iterators of its own std::vector
import os, sys
d, nf, nt = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.makedirs(d, exist_ok=True)
for f in range(nf):
    o = ["#include <vector>"]
    for k in range(nt):
        o += [f"struct C{f}_{k} {{ int a; }};", f"bool f{f}_{k}(std::vector<C{f}_{k}>& v) {{ return v.begin() == v.end(); }}"]
    open(f"{d}/u{f}.cpp", "w").write("\n".join(o) + "\n")
open(f"{d}/main.cpp", "w").write("int main() {}\n")
