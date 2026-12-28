# gen.py <dir> <mode> <files> <headers> <classes per header>
# <files> source files that all include the same <headers> generated headers (macros, classes, templates, inline
# functions). The modes differ in one property of the headers; the declarations in them are the same:
#   plain    include guards; header n includes header n-1
#   order    header n includes three earlier ones, and every file includes its own (fixed) random choice of
#            an eighth of them
#   cycle    as order, but header n includes any three other headers, so many headers include each other in circles
#   if0      as order, but every header has an inactive `#if 0` ... `#endif` group before its include guard (Qt's headers
#            carry notes for a Qt tool there). ftlc 0.4.28 rejects this valid program, see extra/inactive-if-before-guard
#   if0cycle both: as cycle, with the inactive group of if0
#   static   as plain, with one unused `static int` variable in every header
#   noguard  no include guards and no includes between headers
#   std      as plain, and every header includes 20 standard C++ headers
#   c        C files and C headers, otherwise as plain
import os, random, sys
d, mode, nf, nh, nc = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
assert mode in "plain order cycle if0 if0cycle static noguard std c".split()
os.makedirs(d, exist_ok=True)
STD = ("algorithm array bitset chrono complex deque functional iomanip iterator limits list map memory numeric "
       "optional set sstream string unordered_map vector").split()
rnd = random.Random(1)

def bias(h, k, inc): return "".join(f"H{x}_ADD(" for x in inc) + str(h + k) + ")" * len(inc)  # uses a macro of each included header
def cxx(c, h, k, inc):
    return f"""#define {c}_SCALE(x) ((x) * {k % 7 + 2} + {k})
enum class {c}Kind : int {{ None, Small = {k + 1}, Large = {k + 100} }};
struct {c} {{
    using Kind = {c}Kind;
    int a = {k}, b = {bias(h, k, inc)};
    Kind kind = Kind::None;
    explicit {c}(int x) : a(x), kind(x > 9 ? Kind::Large : Kind::Small) {{}}
    int total(int n) const {{ int s = b; for (int i = 0; i < n; ++i) s += {c}_SCALE(a + i); return s; }}
    bool operator==(const {c}& o) const {{ return a == o.a && b == o.b; }}
    friend int weight(const {c}& o) {{ return o.a * int(o.kind); }}
}};
template <class T, int N> struct {c}Box {{
    T items[N];
    template <class F> int fold(F f) const {{ int s = 0; for (const T& t : items) s += f(t); return s; }}
    int size() const {{ return N; }}
}};
template <class T> inline int measure(const {c}& c, const T& t) {{ return c.total(int(sizeof(t))) + weight(c); }}
inline int twice_{c}(int x) {{ return {c}(x).total(2) + {c}(x + 1).total(3); }}"""

def plain_c(c, h, k, inc):
    return f"""#define {c}_SCALE(x) ((x) * {k % 7 + 2} + {k})
enum {c}Kind {{ {c}None, {c}Small = {k + 1}, {c}Large = {k + 100} }};
typedef struct {c} {{
    int a, b;
    enum {c}Kind kind;
}} {c};
typedef int (*{c}Fn)(const {c}* o, int n);
extern int {c}_apply(const {c}* o, {c}Fn fn, int n);
static inline {c} {c}_make(int x) {{ {c} r = {{ x, {bias(h, k, inc)}, x > 9 ? {c}Large : {c}Small }}; return r; }}
static inline int {c}_total(const {c}* o, int n) {{ int s = o->b; for (int i = 0; i < n; ++i) s += {c}_SCALE(o->a + i); return s; }}
static inline int {c}_equal(const {c}* o, const {c}* p) {{ return o->a == p->a && o->b == p->b; }}
static inline int {c}_weight(const {c}* o) {{ return o->a * (int)o->kind; }}
static inline int twice_{c}(int x) {{ {c} p = {c}_make(x), q = {c}_make(x + 1); return {c}_total(&p, 2) + {c}_total(&q, 3); }}"""

for h in range(nh):
    guard = mode != "noguard"
    o = [f"#ifndef H{h}_H", f"#define H{h}_H"] if guard else []
    if mode in ("if0", "if0cycle"): o = ["#if 0", "#pragma a_note_for_some_tool", "#endif"] + o
    if mode == "std": o += [f"#include <{s}>" for s in STD]
    if mode in ("order", "if0"): inc = rnd.sample(range(h), min(h, 3))
    elif mode in ("cycle", "if0cycle"): inc = rnd.sample([x for x in range(nh) if x != h], 3)
    else: inc = [h - 1] if h and guard else []
    o += [f"#define H{h}_ADD(x) (x) + {h}"] + [f'#include "h{x}.h"' for x in inc]
    if mode == "static": o += [f"static int counter{h};"]
    o += [(plain_c if mode == "c" else cxx)(f"C{h}_{k}", h, k, inc) for k in range(nc)]
    open(f"{d}/h{h}.h", "w").write("\n".join(o + ["#endif"] * guard) + "\n")
ext = "c" if mode == "c" else "cpp"
for f in range(nf):
    c, order = f"C{f % nh}_{f // nh % nc}", list(range(nh))
    if mode in ("order", "cycle", "if0", "if0cycle"):
        rnd.shuffle(order)
        order = [f % nh] + order[:max(1, nh // 8)]
    o = [f'#include "h{x}.h"' for x in order]
    if mode == "c": o += [f"int unit{f}(int x) {{ {c} p = {c}_make(x + {f}); return {c}_weight(&p) + twice_{c}(x); }}"]
    else: o += [f"int unit{f}(int x) {{",
                f"    {c}Box<{c}, 2> b{{{{{c}(x), {c}(x + {f})}}}};",
                f"    return b.fold([](const {c}& c) {{ return measure(c, c.a); }}) + twice_{c}(x) + b.size();", "}"]
    open(f"{d}/unit{f}.{ext}", "w").write("\n".join(o) + "\n")
arg = "void" if mode == "c" else ""
open(f"{d}/main.{ext}", "w").write("#include <stdio.h>\n" + "".join(f"int unit{f}(int);\n" for f in range(nf))
    + "int main(int argc, char** argv) {\n    unsigned s = 0;\n"
    + "".join(f"    s = s * 31 + unit{f}(argc);\n" for f in range(nf)) + '    printf("%u\\n", s);\n    return 0;\n}\n')
