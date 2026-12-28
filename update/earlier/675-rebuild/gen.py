# gen.py <dir> <files> <classes per file>: a program of <files> library files and a small main.cpp.
# Every function is used. Only main.cpp is meant to be edited.
import os, sys
d, nf, nc = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.makedirs(d, exist_ok=True)
for f in range(nf):
    o = ["#include <algorithm>", "#include <string>", "#include <vector>", '#include "lib.h"']
    for k in range(nc):
        c = f"C{f}_{k}"
        o += [f"struct {c} {{", "    int a, b;", "    int total(int x) const;",
              f"    void fill(std::vector<{c}>& v, int x) const;", "    std::string name() const;", "};",
              f"int {c}::total(int x) const {{ std::vector<{c}> v; fill(v, x); int s = 0;"
              f" for (const {c}& e : v) s += e.a * b; return s + int(name().size()); }}",
              f"void {c}::fill(std::vector<{c}>& v, int x) const {{ for (int i = 0; i < x; ++i) v.push_back({c}{{a + i, b}});"
              f" std::sort(v.begin(), v.end(), [](const {c}& p, const {c}& q) {{ return p.a > q.a; }}); }}",
              f"std::string {c}::name() const {{ return \"{c}:\" + std::to_string(a) + \"/\" + std::to_string(b); }}"]
    o += [f"int lib{f}(int x) {{ int s = 0;"] + [f"    s += C{f}_{k}{{x, {k + 1}}}.total(x % 7 + 2);" for k in range(nc)] + ["    return s; }"]
    open(f"{d}/lib{f}.cpp", "w").write("\n".join(o) + "\n")
open(f"{d}/lib.h", "w").write("".join(f"int lib{f}(int x);\n" for f in range(nf)))
open(f"{d}/main.cpp", "w").write('#include <cstdio>\n#include "lib.h"\nint main(int argc, char**) {\n    long s = 0;\n'
    + "".join(f"    s += lib{f}(argc);\n" for f in range(nf)) + '    std::printf("%ld\\n", s + 1);\n    return 0;\n}\n')
