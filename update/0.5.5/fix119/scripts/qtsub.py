# qtsub.py <compiler> <regex of files to keep>  |  dd <compiler> <error text> <regex>: Widgets command with a subset of its C++ files, -fsyntax-only not used; no objects
import json,sys,subprocess,re,os
c=json.load(open('<qt>/scratch/report/upd/w055/widgets-f119c-five.cmd.json')); c=c['cmd'] if isinstance(c,dict) else c
i=next(k for k,x in enumerate(c) if x.endswith('/ftlc')); a=c[i+1:]; fl=[]; src=[]; skip=False
for x in a:
    if skip: skip=False; continue
    if x=='-o': skip=True; continue
    if x=='--time': continue
    (src if x.endswith(('.cpp','.cc')) else fl).append(x)
def go(cc,s):
    r=subprocess.run(['systemd-run','--user','--scope','-q','-p','MemoryMax=12G','-p','MemorySwapMax=0',cc,*fl,*s,'-o','<qt>/scratch/report/v055/fix119/work/sub.out'],capture_output=True,text=True,errors='replace',cwd='<qt>/scratch/report/upd/w055/build',env={**os.environ,'FTLC_JOBS':'6','FTLC_NOCACHE':'1'})
    return [l for l in re.sub(r'\x1b\[[0-9;]*m','',r.stdout+r.stderr).split('\n') if 'error: ' in l]
if sys.argv[1]!='dd':
    s=[x for x in src if re.search(sys.argv[2],x)]; e=go(sys.argv[1],s); print(len(s),'files',len(e),'errors'); print('\n'.join(l.split('/src/')[-1][:170] for l in e[:int(os.environ.get('N','6'))]))
else:
    cc,want,rx=sys.argv[2:5]; k=[x for x in src if re.search(rx,x)]; bad=lambda s:any(want in l for l in go(cc,s)); assert bad(k); n=2
    while len(k)>1:
        z=max(1,len(k)//n); done=False
        for i in range(0,len(k),z):
            t=k[:i]+k[i+z:]
            if t and bad(t): k=t; n=max(n-1,2); done=True; break
        if not done:
            if z==1: break
            n=min(len(k),n*2)
    print('\n'.join(k)); print('\n'.join(go(cc,k)[:8]))
