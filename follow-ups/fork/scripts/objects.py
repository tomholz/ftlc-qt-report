# objects.py <cmd.json> <out.json>: read the options out of the application's 1,153 ftlc source objects ("ftlc-unit 1": key, length, text) -> <out.json> [{obj,path,lang,...}]
import json,collections,sys
c=json.load(open(sys.argv[1]))['cmd']; out=[]; stat=collections.defaultdict(collections.Counter)
for o in [a for a in c if a.endswith('.o')]:
    b=open(o,'rb').read(); i=b.index(b'ftlc-unit 1\n')+12; u=dict(obj=o,incdir=[],keys=[])
    while i<len(b):
        j=b.find(b'\n',i); w=b[i:j].split()
        if len(w)!=2 or not w[1].isdigit(): break
        k=w[0].decode(); n=int(w[1]); v=b[j+1:j+1+n].decode('latin1'); i=j+1+n+1
        if k=='incdir': u['incdir'].append(v)
        elif k in('header','defs','undefs'): continue
        else:
            u['keys'].append(k)
            if len(v)<20000: u[k]=v
    for k in u:
        if k not in('obj','path','incdir','predefs','keys') : stat[k][u[k] if len(u[k])<60 else 'long']+=1
    stat['keys'][' '.join(u['keys'])]+=1; out.append(u)
json.dump(out,open(sys.argv[2],'w'))
for k,v in stat.items(): print(k,v.most_common(8))
import os; print('missing sources',sum(not os.path.exists(u['path']) for u in out),[u['path'] for u in out if not os.path.exists(u['path'])][:3])
roots=collections.Counter('/'.join(p.split('/')[:7]) for u in out for p in [u['path'],*u['incdir']]); print(roots)
print(out[0]['predefs'][:900])
