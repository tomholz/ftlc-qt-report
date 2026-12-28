# gen.py M D: lib.h tests M macros and is included through D nested headers; a.cpp includes the outermost one
import sys
m, d = int(sys.argv[1]), int(sys.argv[2])
open("lib.h", "w").write("#pragma once\n" + "".join(f"#ifdef OPT_{i}\nint opt_{i};\n#endif\n" for i in range(m)))
for i in range(d):
    open(f"p{i}.h", "w").write("#pragma once\n#include \"" + (f"p{i + 1}.h" if i + 1 < d else "lib.h") + '"\n')
open("a.cpp", "w").write('#include "p0.h"\nint main() { return 0; }\n')
open("b.cpp", "w").write("int b;\n")
