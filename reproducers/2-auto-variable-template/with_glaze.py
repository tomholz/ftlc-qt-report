# with_glaze.py <types> <members> <skipped keys>: structs read as JSON with glaze 9.1.0 (needs its headers, -I <glaze>/include).
# Each has a glz::meta with `modify` that names <skipped keys> JSON keys to ignore; 0: no glz::meta.
import sys
n, m, e = map(int, sys.argv[1:4])
print("#include <glaze/json.hpp>\n#include <cstdio>\n#include <optional>\n#include <string>")
for t in range(n):
    print(f"struct T{t} {{ " + " ".join(f"std::optional<int> member{i};" for i in range(m)) + " };")
    if e: print(f"template <> struct glz::meta<T{t}> {{ static constexpr auto modify = glz::object("
                + ", ".join(f'"ignored{i}", glz::skip{{}}' for i in range(e)) + "); };")
print('int main() {\n    std::string b = R"({"member0": 7' + (', "ignored0": [1, 2]' if e else "") + '})";\n    int s = 0;')
for t in range(n): print(f"    {{ T{t} v{{}}; auto r = glz::read_json(v, b); s = s * 3 + v.member0.value_or(1) + bool(r); }}")
print('    std::printf("%d\\n", s);\n}')
