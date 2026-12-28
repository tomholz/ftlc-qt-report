#!/usr/bin/env python3
# samples.py <binary> <report.txt> [0|1]: which functions create the expression nodes that nothing keeps (0) or that stay in a tree (1). Inclusive share per function.
import sys,subprocess,bisect,re,collections
b,f=sys.argv[1:3]; want=sys.argv[3] if len(sys.argv)>3 else '0'
syms=sorted((int(a,16),n) for a,t,n in (l.split(' ',2) for l in subprocess.run(['nm','-C','--defined-only',b],capture_output=True,text=True).stdout.splitlines()) if t in 'tTwW')
ad=[s[0] for s in syms]
def name(pc):
    n=syms[bisect.bisect_right(ad,pc)-1][1]; n=re.sub(r'\(anonymous\d*\)::','',n); return n.replace('Ftl::','')
inc=collections.Counter(); direct=collections.Counter(); tot=collections.Counter()
for l in open(f,errors='replace'):
    if not l.startswith('SAMPLE'): continue
    p=l.split(); tot[p[1]]+=1
    if p[1]!=want: continue
    fr=[name(int(x,16)-1) for x in p[2:]]
    for n in set(fr): inc[n]+=1
    direct[' < '.join(x.replace('Parser::','') for x in fr[1:6])]+=1
n=tot[want]; print('samples: unreached',tot['0'],'kept',tot['1'])
for k,v in inc.most_common(70): print(f'{100*v/n:5.1f}%  {k}')
print('--- innermost callers')
for k,v in direct.most_common(40): print(f'{100*v/n:5.1f}%  {k}')
