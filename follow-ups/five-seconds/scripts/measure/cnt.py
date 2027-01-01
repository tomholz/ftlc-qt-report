#!/usr/bin/env python3
# cnt.py <FTLC_COUNT file> [top]: sums per kind (alone/child/prefix) and per source area: files, 1e9 instructions (parse / lower / code+write), CPU s, system s, page faults
import sys,re,collections
def area(x):
    m=re.search(r'/qtbase/src/(\w+)/',x)
    if m: return 'qt-'+m[1]
    for k in ('/app/src/src/','/app/ftlc3/','/app-libs/','/build-ftlc24/','/qtnetworkauth/','/na/','/scratch/','<runtime>','/pre/'):
        if k in x: return k
    return 'other'
A=collections.defaultdict(lambda:[0]*8); rows=[]
for l in open(sys.argv[1]):
    p=l.split()
    if not p or p[0] not in('child','prefix','alone') or len(p)<8: continue
    m=dict(x.split('=') for x in p[7:]); ins=int(p[1]); par=int(m.get('parse',0)); low=int(m.get('lower',par)); 
    r=(p[0],area(p[6]),ins/1e9,par/1e9,(low-par)/1e9,(ins-low)/1e9,float(p[2]),int(m.get('sys_us',0))/1e6,int(m.get('faults',0)),p[6])
    rows.append(r)
    for key in ((r[0],'*'),(r[0],r[1])):
        a=A[key]; a[0]+=1
        for i in range(2,9): a[i-1]+=r[i]
print('%-8s %-16s %5s %8s %7s %6s %7s %7s %6s %8s'%('kind','area','files','instr','parse','lower','code','cpu s','sys s','faults'))
for k in sorted(A): a=A[k]; print('%-8s %-16s %5d %8.1f %7.1f %6.1f %7.1f %7.1f %6.1f %8d'%(k[0],k[1],a[0],a[1],a[2],a[3],a[4],a[5],a[6],a[7]))
T=[sum(r[i] for r in rows) for i in range(2,9)]; print('%-8s %-16s %5d %8.1f %7.1f %6.1f %7.1f %7.1f %6.1f %8d'%('all','',len(rows),*T))
n=int(sys.argv[2]) if len(sys.argv)>2 else 0
for r in sorted(rows,key=lambda r:-r[6])[:n]: print('  %-6s %6.2fe9 parse %5.2f code %5.2f cpu %5.2f sys %4.2f flt %6d %s'%(r[0],r[2],r[3],r[5],r[6],r[7],r[8],r[9][-60:]))
