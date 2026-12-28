#!/usr/bin/env python3
"""why2.py <log>: repeated reads per header group, and the causes with the including file."""
import re,sys,collections
t=open(sys.argv[1],errors='replace').read(); sh=lambda f: re.sub(r'^.*/(?=qtbase/|build/)','',f)
L=re.findall(r'^WHY (\w+) (\S*?)(?: because (\S+?))?:\d+ open',t,re.M)
r=collections.Counter(sh(f) for k,f,_ in L if k=='reread'); print('read',sum(k=='read' for k,_,_ in L),'reread',sum(r.values()),'of them harfbuzz',sum(n for f,n in r.items() if 'harfbuzz' in f))
for f,n in r.most_common(14): print('  ',n,f)
c=collections.Counter()
for i,(k,f,w) in enumerate(L):
    if k=='cycle': c['cycle',sh(L[i+1][1])+' -> '+sh(f)]+=1
    elif k in('state','plain','internal'): c[k,sh(f)+(' because '+sh(w) if w else '')]+=1
for (k,f),n in c.most_common(22): print('  ',n,k,f)
