#!/usr/bin/env python3
"""import_cost.py <ftlc with the probe plugin> <folder>: 400 files that need the same 2000 classes, handed over in five ways. Best of 3, CPUs 8-23."""
import sys,os,subprocess,time,resource
F,D=sys.argv[1:]; N=400
body="\n".join(f"struct S{i} {{ int a, b; int sum() const {{ return a + b + {i}; }} }};\ninline int big{i}(int x) {{ return S{i}{{x, x}}.sum(); }}" for i in range(2000))+"\n"
st="static void unused_helper();\n"
def case(name,files):
    d=f"{D}/{name}"; os.makedirs(d,exist_ok=True)
    for f,s in files.items(): open(f"{d}/{f}","w").write(s)
    use=files['use']
    for k in range(N): open(f"{d}/u{k}.cpp","w").write(use+f"int use{k}(int x) {{ return big{k}(x); }}\n")
    open(f"{d}/main.cpp","w").write("".join(f"int use{k}(int);\n" for k in range(N))+"int main() { int s = 0;\n"+"".join(f"s += use{k}(0);\n" for k in range(N))+f"return s != {N*(N-1)//2}; }}\n")
    best=None
    for _ in range(3):
        t=time.time(); p=subprocess.Popen(['taskset','-c','8-23',F,'-std=c++20','-w',*[f'{d}/u{k}.cpp' for k in range(N)],f'{d}/main.cpp','-o',f'{d}/a'],env={**os.environ,'FTLC_NOCACHE':'1'},stderr=subprocess.PIPE)
        err=p.stderr.read(); _,s,u=os.wait4(p.pid,0); w=time.time()-t
        if s: print(name,'FAILED',err.decode()[-600:]); return
        if best is None or w<best[0]: best=(w,u.ru_maxrss/1024)
    ok=subprocess.run([f'{d}/a']).returncode
    print(f"{name:34} {best[0]:6.2f} s {best[1]:7.0f} MB  program exit {ok}  plugin calls {err.count(b'provide:')}",flush=True)
g=lambda s:'#ifndef H_H\n#define H_H\n'+s+'#endif\n'
case('header',{'h.h':g(body),'use':'#include "h.h"\n'})
case('header-with-static',{'h.h':g(st+body),'use':'#include "h.h"\n'})
case('import-in-each-file',{'h.prb':body,'use':'__import("h.prb");\n'})
case('import-in-header',{'h.prb':body,'h.h':g('__import("h.prb");\n'),'use':'#include "h.h"\n'})
case('import-in-header-with-static',{'h.prb':body,'h.h':g(st+'__import("h.prb");\n'),'use':'#include "h.h"\n'})
