#!/usr/bin/env python3
# srccmp.py <specs a> <build a> <specs b> <build b> [WEIGHTS json]: compare two orchestrated builds object by object, matched by source
# (object names differ when the prefix differs). Prints how many sources have byte-identical objects.
import json,sys,os
def objs(sp,out,WT):
    m={}
    for s in json.load(open(sp)):
        lst=f"{out}/{s['name']}.list"
        if not os.path.exists(lst): continue
        L=[l for l in open(lst).read().split('\n') if l and not l.startswith('runtime ')]
        S=s['sources']
        if WT: S=[S[i] for i in sorted(range(len(S)),key=lambda i:-WT.get(S[i],0))]
        for x,o in zip(S,L): m[x]=o
    return m
WT=json.load(open(sys.argv[5])) if len(sys.argv)>5 else {}
a=objs(sys.argv[1],sys.argv[2],WT); b=objs(sys.argv[3],sys.argv[4],WT); same=diff=0; D=[]
for x in a:
    if x not in b: continue
    if open(a[x],'rb').read()==open(b[x],'rb').read(): same+=1
    else: diff+=1; D.append(x)
print('sources in both',same+diff,'identical objects',same,'different',diff)
for x in D[:12]: print('  ',x.replace('<qt>/',''), os.path.getsize(a[x]), os.path.getsize(b[x]))
json.dump([[x,a[x],b[x]] for x in D],open('<tmp>
