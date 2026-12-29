# ic_table.py: what a forked child would still do after a prefix snapshot, in user-space instructions (independent of machine load). Reads raw/ic-*.txt
import os,statistics as st
R=os.path.dirname(os.path.abspath(__file__))+'/../raw/'
def rd(m):
    d={}
    for l in open(f'{R}ic-{m}.txt'):
        r=l.split(None,3); d[r[3].strip()]=(int(r[0]),float(r[1])+float(r[2]))
    return d
P1=min(int(l.split()[0]) for l in open(R+'ic-prefix.txt')); P2=min(int(l.split()[0]) for l in open(R+'ic-prefix2.txt'))
pl,w1,w2=rd('plain'),rd('with'),rd('with2'); bad={x for x in pl if 'modsfilterform.cpp' in x}; k=[x for x in pl if x not in bad]; n=len(k)
G=1e9; tot=sum(pl[x][0] for x in k); r1=[w1[x][0]-P1 for x in k]; r2=[w2[x][0]-P2 for x in k]
print(f'{n} application sources; instructions in units of 10^9 (whole compile of one file to a machine-code object at -O3)')
print(f'prefix 1 (198 library headers) alone: {P1/G:.2f};  prefix 2 (prefix 1 + 155 application headers) alone: {P2/G:.2f}')
print('| | Sum | Median file | Share of today |\n|---|---:|---:|---:|')
print(f'| each file alone (today) | {tot/G:.1f} | {st.median(pl[x][0] for x in k)/G:.2f} | 100% |')
print(f'| left after prefix 1 | {sum(r1)/G:.1f} | {st.median(r1)/G:.2f} | {sum(r1)/tot:.0%} |')
print(f'| left after prefix 2 | {sum(r2)/G:.1f} | {st.median(r2)/G:.2f} | {sum(r2)/tot:.0%} |')
print(f'one clean build of the {n} files: today {tot/G:.1f}; prefix 1 once + children {(P1+sum(r1))/G:.1f}; prefix 2 once + children {(P2+sum(r2))/G:.1f}')
q=lambda v,p: sorted(v)[int(len(v)*p)]/G
for nm,v in (('today',[pl[x][0] for x in k]),('after prefix 1',r1),('after prefix 2',r2)): print(f'  {nm:15} per file: 10% {q(v,.1):.3f}  25% {q(v,.25):.3f}  50% {q(v,.5):.3f}  75% {q(v,.75):.3f}  90% {q(v,.9):.3f}  max {max(v)/G:.2f}')
print('largest after prefix 2 (today -> after prefix 1 -> after prefix 2):')
for x in sorted(k,key=lambda x:-(w2[x][0]-P2))[:8]: print(f'  {x.split("/")[-1]:26} {pl[x][0]/G:.2f} -> {(w1[x][0]-P1)/G:.2f} -> {(w2[x][0]-P2)/G:.2f}')
neg=[x for x in k if w2[x][0]<P2 or w1[x][0]<P1]; print('files below the prefix alone:',len(neg))
print(f'seconds per 10^9 instructions in these runs (user+sys of the plain run): {sum(pl[x][1] for x in k)/tot*G:.3f}; prefix runs: {min(float(l.split()[1])+float(l.split()[2]) for l in open(R+"ic-prefix.txt"))/P1*G:.3f}')
