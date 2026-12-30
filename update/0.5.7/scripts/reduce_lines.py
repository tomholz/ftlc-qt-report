#!/usr/bin/env python3
# rd.py <dir> <bad compiler> <good compiler> <text> <file order...>: drop lines while bad gives <text> and good builds
import sys,subprocess,os
d,bad,good,text=sys.argv[1:5]; order=sys.argv[5:]
names=[n for n in sorted(os.listdir(d)) if n.endswith(('.h','.cpp'))]
F={n:open(f'{d}/{n}').read().split('\n') for n in names}
def ok():
    for n in names: open(f'{d}/{n}','w').write('\n'.join(F[n]))
    b=subprocess.run([bad,'-w',*order,'-o','/dev/null'],cwd=d,capture_output=True,text=True,env={**os.environ,'FTLC_NOCACHE':'1'})
    if text not in b.stderr: return False
    g=subprocess.run([good,'-w',*order,'-o',d+'/pp'],cwd=d,capture_output=True,text=True,env={**os.environ,'FTLC_NOCACHE':'1'})
    if g.returncode: return False
    return subprocess.run(['g++','-fsyntax-only','-w',*order],cwd=d,capture_output=True).returncode==0
assert ok()
ch=True
while ch:
    ch=False
    for n in names:
        i=0
        while i<len(F[n]):
            keep=F[n][i]; 
            if not keep.strip(): del F[n][i]; continue
            del F[n][i]
            if ok(): ch=True
            else: F[n].insert(i,keep); i+=1
ok()
for n in names: print('==',n); print('\n'.join(F[n]))
