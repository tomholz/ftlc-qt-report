# gen.py N [plain]: N classes with `operator co_await` (plain: `operator+`), then a table of a million numbers
import sys
n, op = int(sys.argv[1]), "+" if "plain" in sys.argv else " co_await"
print("#include <coroutine>")
for i in range(n):
    print(f"struct A{i} {{ std::suspend_never operator{op}(); }};")
print("const unsigned char t[] = {" + ("1," * 50 + "\n") * 20000 + "0};")
print("int main() { return t[1000000]; }")
