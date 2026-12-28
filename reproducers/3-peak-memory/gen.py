# gen.py <dir> <files> <classes per file> [unused]
# <files> source files, each with <classes per file> classes of five member functions defined outside the class.
# main calls into every file and reaches every function; with "unused" main calls nothing.
import os, sys
d, nf, nc = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
used = "unused" not in sys.argv[4:]
os.makedirs(d, exist_ok=True)
for f in range(nf):
    o = []
    for k in range(nc):
        c = f"C{f}_{k}"
        o += f"""struct {c} {{
    int data[16];
    int count = 0;
    void fill(int seed);
    int sum(int from, int to) const;
    int find(int value) const;
    void sort();
    int run(int seed);
}};
void {c}::fill(int seed) {{
    count = seed % 13 + 3;
    for (int i = 0; i < count; ++i) {{
        if (i % 3 == 0) data[i] = seed * {k + 1} + i;
        else if (i % 3 == 1) data[i] = seed - i * {f + 2};
        else data[i] = (seed ^ i) + {k};
    }}
}}
int {c}::sum(int from, int to) const {{
    int s = 0;
    for (int i = from; i < to && i < count; ++i) {{
        int v = data[i];
        if (v < 0) s -= v * {k + 3};
        else s += v / {k % 9 + 2};
    }}
    return s;
}}
int {c}::find(int value) const {{
    int best = -1, gap = 1 << 30;
    for (int i = 0; i < count; ++i) {{
        int g = data[i] > value ? data[i] - value : value - data[i];
        if (g < gap) {{
            gap = g;
            best = i;
        }}
    }}
    return best;
}}
void {c}::sort() {{
    for (int i = 1; i < count; ++i) {{
        int v = data[i], j = i - 1;
        while (j >= 0 && data[j] > v) {{
            data[j + 1] = data[j];
            --j;
        }}
        data[j + 1] = v;
    }}
}}
int {c}::run(int seed) {{
    fill(seed);
    sort();
    int s = sum(0, count) + find(seed * {k + 2});
    for (int i = 0; i + 1 < count; i += 2) s = s * 17 + sum(i, i + 2);
    return s;
}}""".split("\n")
    o += [f"int unit{f}(int x) {{", "    unsigned s = 0;"]
    o += [f"    {{ C{f}_{k} c; s = s * 31 + c.run(x + {k}); }}" for k in range(nc)] + ["    return int(s);", "}"]
    open(f"{d}/unit{f}.cpp", "w").write("\n".join(o) + "\n")
calls = range(nf if used else 0)
open(f"{d}/main.cpp", "w").write("#include <stdio.h>\n" + "".join(f"int unit{f}(int);\n" for f in calls)
    + "int main(int argc, char**) {\n    unsigned s = 0;\n"
    + "".join(f"    s = s * 31 + unit{f}(argc);\n" for f in calls) + '    printf("%u\\n", s);\n}\n')
