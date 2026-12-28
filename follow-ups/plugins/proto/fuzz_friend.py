#!/usr/bin/env python3
"""fuzz_circles.py <first seed> <count>: small random programs whose headers include each other in circles that are cut with `#ifndef GUARD / #include / #endif`
(as in qt-2-circles.patch); g++ accepts every one that is kept; prints those that ftlc rejects or that give another result."""
import sys,os,random,subprocess,re
P='<qt>/scratch/report/plugins'; V='<qt>/scratch/report/v050all'
CC={'released':('<qt>/ftlc-0.5.0/ftlc',{}),'baseline':(V+'/../v050base/work/base/build/ftlc',{}),'memo':(V+'/work/n/amemo/build/ftlc',{'FTLC_HDRMEMO':'1'})}
a,n=map(int,sys.argv[1:]); kept=0; bad={k:[] for k in CC}
for seed in range(a,a+n):
    r=random.Random(seed); d=f'{P}/work/fuzz2/{seed}'; os.makedirs(d,exist_ok=True); H=r.randint(3,6); U=r.randint(2,4)
    for h in range(H):
        inc=lambda: ''.join((f'#ifndef H{k}_H\n#include "h{k}.h"\n#endif\n' if r.random()<.6 else f'#include "h{k}.h"\n') for k in r.sample(range(H),r.randint(0,2)) if k!=h)
        pre,top,end=inc() if r.random()<.4 else '',inc(),inc() if r.random()<.5 else ''
        open(f'{d}/h{h}.h','w').write(f'{pre}#ifndef H{h}_H\n#define H{h}_H\n{top}enum class E{h} {{ a, b }}; struct S{h} {{ int v; }};\ninline bool operator==(S{h} x, E{h} y) {{ return x.v == int(y); }}\n{"struct D%d { int v; friend constexpr bool operator==(D%d a, D%d b) { return a.v == b.v; } }; static_assert(D%d{1} == D%d{1});\n" % (h,h,h,h,h) if r.random()<.5 else ""}{end}#endif\n')
    for u in range(U):
        use=r.sample(range(H),r.randint(1,H)); s=''.join(f'#include "h{k}.h"\n' for k in use)
        open(f'{d}/u{u}.cpp','w').write(s+f'int f{u}() {{ return 0'+''.join(f' + (S{k}{{1}} == E{k}::b)' for k in use)+'; }\n')
    open(f'{d}/main.cpp','w').write(''.join(f'int f{u}();\n' for u in range(U))+'int main() { return 0'+''.join(f' + f{u}()' for u in range(U))+'; }\n')
    src=[f'{d}/u{u}.cpp' for u in range(U)]+[f'{d}/main.cpp']
    if subprocess.run(['g++','-std=c++20',*src,'-o',d+'/g'],capture_output=True).returncode: continue
    kept+=1; want=subprocess.run([d+'/g']).returncode
    for k,(c,e) in CC.items():
        q=subprocess.run([c,'-std=c++20',*src,'-o',d+'/a'],capture_output=True,text=True,env={**os.environ,**e,'FTLC_NOCACHE':'1'})
        if q.returncode: bad[k].append((seed,(re.findall('error:.*',q.stderr) or ['?'])[0][:110]))
        elif subprocess.run([d+'/a']).returncode!=want: bad[k].append((seed,'other result'))
print('programs g++ accepts:',kept)
for k,b in bad.items(): print(k,'fails',len(b),b[:4])
