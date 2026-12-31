#!/usr/bin/env python3
# tables.py: raw/tables.md from raw/kit/<row>.<round>.txt, work/wk/widgets-<row>.<round>.log and raw/app/<row>.<round>.txt
import re,os,sys; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0,'scripts'); from sum import read
N=[('rel59','0.5.9 released'),('min59','0.5.9 with the four fixes'),('b59','0.5.9 baseline'),('off59','0.5.9 everything, switches off'),('e59','0.5.9 everything on'),('dead59','0.5.9 everything on, with the fault of our 0.5.7 patch'),('qtb59','0.5.9 baseline, one `static` less in Qt'),('qt59','0.5.9 everything on, one `static` less in Qt'),('b57','0.5.7 baseline'),('e57','0.5.7 everything on, as published'),('fix57','0.5.7 everything on, fault repaired')]
P=('lex + preprocess','parse + sema','lower to IR','optimize + codegen')
def j(v): return ' / '.join(v)
print('Widgets\n\n| | errors | wall, s | CPU user+system, s | read, s | analyse, s | lower, s | back end, s | peak, GiB |\n|---|---|---|---|---|---|---|---|---|')
for r,n in N:
    c=[[] for _ in range(8)]
    for k in 1,2:
        f=f'raw/kit/{r}.{k}.txt'
        if not os.path.exists(f): continue
        t=open(f).read(); m=re.search(r'(\d+) errors, wall ([\d.]+) s, CPU ([\d.]+) user \+ ([\d.]+) system.*peak memory ([\d.]+)',t)
        if not m: continue
        l=re.sub(r'\x1b\[[0-9;]*m','',open(f'work/{"wk2" if r.startswith("qt") else "wk"}/widgets-{r}.{k}.log',errors='replace').read())
        for i,x in enumerate((m[1],m[2],f'{float(m[3])+float(m[4]):.0f}')): c[i].append(x)
        for i,p in enumerate(P):
            q=re.search(re.escape(p)+r'\s+([\d.]+) us',l); c[3+i].append(f'{float(q[1])/1e6:.1f}' if q else '-')
        c[7].append(m[5])
    if c[0]: print(f'| {n} | '+' | '.join(map(j,c))+' |')
print('\nApplication\n\n| | wall, s | read, s | analyse, s | lower, s | back end, s | peak, GiB | 10^9 instructions |\n|---|---|---|---|---|---|---|---|')
for r,n in N:
    R=[f'raw/app/{r}.{k}.txt' for k in (1,2) if os.path.exists(f'raw/app/{r}.{k}.txt')]
    if not R: continue
    t=[open(f,errors='replace').read() for f in R]
    if any('; not run' in x for x in t): print(f'| {n} | '+j([x.split('; ')[1][:60].strip() if '; not run' in x else 'ran' for x in t])+' |'); continue
    R=[read(f) for f in R]; print(f'| {n} | '+' | '.join(j([f%x[k] for x in R]) for k,f in(('wall','%.1f'),('lex','%.1f'),('parse','%.1f'),('lower','%.1f'),('opt','%.1f'),('peak','%.2f'),('ins','%.0f')))+' |')
