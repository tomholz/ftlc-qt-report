#!/usr/bin/env python3
"""why.py <log> [n]: count the FTLC_WHY lines of a build: reads, repeated reads, and what stopped the reuse of a header."""
import re,sys,collections
t=open(sys.argv[1],errors='replace').read(); m=int(sys.argv[2]) if len(sys.argv)>2 else 12
c=collections.defaultdict(collections.Counter)
for k,f in re.findall(r'^WHY (\w+) (\S*) open',t,re.M): c[k][re.sub(r'^.*/(?=qtbase/|build/)','',f)]+=1
for k in ('read','reread','state','plain','internal','cycle'):
    print(f'{k}: {sum(c[k].values())} times, {len(c[k])} files')
    if k!='read':
        for f,n in c[k].most_common(m): print('   ',n,f)
