# gen.py <classes> <in|out|none>: classes with four member functions that are never called.
# Each function uses standard containers of its own class, so analysing it instantiates templates.
# in: bodies inside the class; out: bodies after the class; none: declarations only
import sys
n, mode = int(sys.argv[1]), sys.argv[2]
sig = ["int total(int x) const", "void fill(std::vector<{c}>& v, int x) const",
       "std::string name() const", "bool find(const std::map<std::string, {c}>& m, {c}& out) const"]
body = ["{{ std::vector<{c}> v; fill(v, x); int s = 0; for (const {c}& e : v) s += e.a * b; return s; }}",
        "{{ for (int k = 0; k < x; ++k) v.push_back({c}{{a + k, b}});"
        " std::sort(v.begin(), v.end(), [](const {c}& p, const {c}& q) {{ return p.a < q.a; }}); }}",
        "{{ return \"{c}:\" + std::to_string(a) + \"/\" + std::to_string(b); }}",
        "{{ auto it = m.find(name()); if (it == m.end()) return false; out = it->second; return true; }}"]
print("#include <algorithm>\n#include <map>\n#include <string>\n#include <vector>")
for i in range(n):
    c = f"C{i}"
    print(f"struct {c} {{\n    int a, b;")
    for s, b in zip(sig, body):
        print("    " + s.format(c=c) + (" " + b.format(c=c) if mode == "in" else ";"))
    print("};")
    if mode == "out":
        for s, b in zip(sig, body):
            r, rest = s.format(c=c).split(" ", 1)
            print(f"{r} {c}::{rest} " + b.format(c=c))
print("int main() { return 0; }")
