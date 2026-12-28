# gen.py N: a class with N enums of 20 names each
import sys
n = int(sys.argv[1])
print("struct C {")
for i in range(n):
    print(f"    enum E{i} {{ " + ", ".join(f"e{i}_{j}" for j in range(20)) + " };")
print("};\nint main() { return C::e0_0; }")
