#!/usr/bin/env python3
# take_upstream.py <tree>: in every conflict block left by merge3.sh, keep the 0.5.7 side (our side of that block is dropped); prints the blocks
import re,sys,os
t=sys.argv[1]
for d,_,fs in os.walk(t+'/src'):
    for f in fs:
        p=os.path.join(d,f)
        try: s=open(p).read()
        except UnicodeDecodeError: continue
        if '<<<<<<< 0.5.7' not in s: continue
        s2,n=re.subn(r"<<<<<<< 0\.5\.7\n(.*?)\|\|\|\|\|\|\| 0\.5\.6\n.*?=======\n.*?>>>>>>> ours\n", lambda m:m[1], s, flags=re.S)
        open(p,'w').write(s2); print(p.split('/src/')[1], n)
