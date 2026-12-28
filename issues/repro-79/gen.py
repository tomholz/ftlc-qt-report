# gen.py N: N classes, each with a private member and a friend operator== that reads it
import sys
n = int(sys.argv[1])
for i in range(n):
    print(f"class K{i} {{ int a = {i}; friend bool operator==(const K{i} &x, const K{i} &y) {{ return x.a == y.a; }} }};")
print("int main() {\n    int r = 0;")
for i in range(n):
    print(f"    {{ K{i} x, y; r += x == y; }}")
print(f"    return r != {n};\n}}")
