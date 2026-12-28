# stocktab.py: the table "on the released source" from raw/stock.txt and raw/stock2.txt
import re,os,sys
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sec=0; R=[]; 
for f in ('stock.txt','stock2.txt'):
    sec=f
    for l in open(f'{P}/raw/{f}'):
        if l.startswith('--'): sec=l[3:].strip(); continue
        m=re.match(r'(\w+)-(released|off|on) \| ([\d.]+) s \| ([\d.]+) Ginstr \| (\d+) MB \| exit of program (\S+) \| (\w+)',l)
        if not m: print('UNPARSED',f,l.strip(),file=sys.stderr); continue
        k=(sec,m[1]); 
        if not R or R[-1][0]!=k: R.append((k,{}))
        R[-1][1].setdefault(m[2],[]).append((float(m[3]),float(m[4]),int(m[5]),m[6],m[7]))
D=['`ops.py 1600 5000`: 1600 flag types with 8000 deleted operators','the same','the same, operators not deleted','the same, operators not deleted','`sig.py 12000`: overloads of a name that also names a template','`friends.py 3000`: 3000 classes befriend one operator','`insts.py 20000`: instances in two files','`casts.py 300 60`: 18,000 cast function pointers in 300 files','`arms.py 400 400`: 400 classes with 20 virtual functions, one per file','`headers.py 300 600`: shared headers','`deps.py 4000 600`: macro dependencies (#393)','`swap.py 3000 6000`: friend `swap`','`unused.py 2000 out`: unused members defined outside their classes']+['`stream.py 3000 6000`: friend `operator<<` of 3000 classes']*3
assert len(D)==len(R)
N=dict(INDEX='05',MEMO='06',SIG='12',ACC='08',LINK='13',WIDE='10',ARMS='09',HDR='04',HFR='11',LAZY='14')
print('| Patch | program | released, s | patched, s | 10^9 instructions | peak, MB |\n|---|---|---|---|---|---|')
for ((s,t),d),s in zip(R,D):
    allr=[x for v in d.values() for x in v]
    if len({(x[3],x[4]) for x in allr})!=1: print('NOT THE SAME PROGRAM',s,t,file=sys.stderr)
    a,b=d['released'],d['on']; j=lambda v,i,f:' / '.join(f%x[i] for x in v)
    print(f"| {N[t]} | {s} | {j(a,0,'%.2f')} | {j(b,0,'%.2f')} | {a[0][1]:.2f} -> {b[0][1]:.2f} | {j(a,2,'%d')} -> {j(b,2,'%d')} |")
