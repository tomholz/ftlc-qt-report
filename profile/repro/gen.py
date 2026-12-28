# gen.py <dispatch|depth|enums|coawait|plain> <n> <dir> : writes a program without Qt that scales one cost
import sys,os
k,n,d=sys.argv[1],int(sys.argv[2]),sys.argv[3]; os.makedirs(d,exist_ok=True)
w=lambda f,t: open(os.path.join(d,f),'w').write(t)
if k=='dispatch':   # n files, each with 10 function pointer types of its own
    for i in range(n):
        w('f%d.cpp'%i,''.join('struct S%d_%d { int v; }; static int c%d_%d(S%d_%d* p) { return p->v; } int (*v%d_%d)(S%d_%d*) = c%d_%d; int u%d_%d() { S%d_%d s{%d}; return v%d_%d(&s); }\n'%((i,j)*10+(j,)+(i,j)) if 0 else
          'struct S{0} {{ int v; }}; static int c{0}(S{0}* p) {{ return p->v; }} int (*v{0})(S{0}*) = c{0}; int u{0}() {{ S{0} s{{{1}}}; return v{0}(&s); }}\n'.format('%d_%d'%(i,j),j) for j in range(10)))
    w('main.cpp',''.join('int u%d_0();\n'%i for i in range(n))+'int main() { return ('+'+'.join('u%d_0()'%i for i in range(n))+') & 1; }\n')
elif k=='depth':    # headers nested n deep; the innermost one tests 20000 macros
    w('h%d.h'%n,'#pragma once\n'+''.join('#ifdef M%d\nint x%d;\n#endif\n'%(i,i) for i in range(20000)))
    for i in range(n): w('h%d.h'%i,'#pragma once\n#include "h%d.h"\n'%(i+1))
    w('main.cpp','#include "h0.h"\nint main() { return 0; }\n'); w('b.cpp','#include "h0.h"\nint b;\n')
elif k=='enums':    # one class with n unscoped enums of 20 names that also exist outside
    w('main.cpp',''.join('enum G%d { %s };\n'%(i,', '.join('e%d_%d'%(i,j) for j in range(20))) for i in range(n))+'struct C {\n'+''.join('enum E%d { %s };\n'%(i,', '.join('e%d_%d'%(i,j) for j in range(20))) for i in range(n))+'};\nint main() { return C::e0_0; }\n')
elif k in ('coawait','plain'):   # n classes with `operator co_await` (or, as a control, `operator+`) in front of 2 million tokens
    op='operator co_await()' if k=='coawait' else 'operator+()'
    w('main.cpp','#include <coroutine>\n'+''.join('struct A%d { std::suspend_never %s; };\n'%(i,op) for i in range(n))+'const unsigned char t[] = {'+('1,'*50+'\n')*20000+'0};\nint main() { return t[1000000]; }\n')
