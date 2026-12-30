#!/usr/bin/env python3
# reduce.py <compiler> <error text> <out list> [extra option ...]: smallest input list (sources and objects) of the Widgets command
# (work/recheck-w/widgets-new-release.cmd.json) that still gives the error text; environment passes through
import json,subprocess,sys,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); cc,want,outf=sys.argv[1:4]; extra=sys.argv[4:]
c=json.load(open(H+'/work/recheck-w/widgets-new-release.cmd.json')); i=next(i for i,x in enumerate(c) if x.endswith('/ftlc')); c=c[i+1:c.index('-o')]
inp=[x for x in c if x.startswith('/') and x.endswith(('.cpp','.cc','.o'))]; n=0
def bad(k):
    global n; n+=1; s=set(k); a=[x for x in c if x not in inp or x in s]
    r=subprocess.run(['systemd-run','--user','--scope','-q','-p','MemoryMax=9G','-p','MemorySwapMax=0','timeout','120',cc,*extra,*a,'-o',H+'/work/reduce.out'],cwd=H+'/work/recheck-w/build',capture_output=True,text=True,errors='replace',env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'6'})
    return want in r.stderr+r.stdout
assert bad(inp), 'the whole list does not give the error'; k=inp; g=2
while len(k)>1:
    z=max(1,len(k)//g); done=False
    for i in range(0,len(k),z):
        t=k[:i]+k[i+z:]
        if t and bad(t): k=t; g=max(g-1,2); done=True; break
    if not done:
        if z==1: break
        g=min(len(k),g*2)
    print(len(k),n,flush=True)
open(outf,'w').write('\n'.join(k)+'\n'); print('\n'.join(x.split('/qtbase/')[-1] for x in k))
