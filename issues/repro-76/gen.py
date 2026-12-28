# gen.py N U: N blocks, each with 10 function pointer types of its own, a function for each and a call through it, spread over U files
import sys
n, u = int(sys.argv[1]), int(sys.argv[2])
for f in range(u):
    o = []
    for i in range(f, n, u):
        for j in range(10):
            s = f"{i}_{j}"
            o += [f"struct S{s} {{ int v; }};", f"static int c{s}(S{s}* p) {{ return p->v; }}", f"int (*v{s})(S{s}*) = c{s};",
                  f"int u{s}() {{ S{s} s{{{j}}}; return v{s}(&s); }}"]
    if f == 0:
        o += [f"int u{i}_1();" for i in range(n)]
        o += ["int main() { return (" + " + ".join(f"u{i}_1()" for i in range(n)) + f") != {n}; }}"]
    open(f"f{f}.cpp", "w").write("\n".join(o) + "\n")
