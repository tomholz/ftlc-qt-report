import sys
n, m = int(sys.argv[1]), int(sys.argv[2])   # n flag types, m string additions
print("template <class E> struct Flags { int v; constexpr Flags(E e) : v(int(e)) {} };")
print("struct Str { Str(const char *); friend Str operator+(const Str &a, const Str &b); };")
for i in range(n):
    e, f = f"E{i}", f"Flags<E{i}>"
    print(f"enum {e} {{ A{i} = 1 }};")
    for a, b in (e, e), (e, f), ("int", f), ("int", e), (e, "int"):
        print(f"void operator+({a}, {b}) = delete;")
for i in range(m):
    print(f"Str f{i}(const Str &a, const Str &b) {{ return a + b; }}")
print("int main() {}")
