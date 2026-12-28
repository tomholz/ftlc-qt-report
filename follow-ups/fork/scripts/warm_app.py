# warm_app.py <fk1 binary> <out name> <object dir> <label>: rebuilds of the application with the fork after edits in the writable copy of its sources; two different edits each
import json,os,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A='<qt>/scratch/forkbuild/agent'; F,out,D,lab=sys.argv[1:5]; S=A+'/app/src/src/'
def build(w):
    n=f'{lab}-{w}'; r=subprocess.run(['bash','-c',f'. {H}/scripts/app-env.sh; exec python3 {H}/scripts/fk.py {n} --bind {A}/app/src <qt>/app/src python3 {A}/app_link.py {F} {A}/app/{out} {D} 24'],env={**os.environ,'CAP':'14G'},capture_output=True,text=True)
    o=json.loads(r.stdout.strip().split('\n')[-1]); t=[l for l in open(f'{H}/raw/fk-{n}.txt',errors='replace') if 'compiled' in l or 'error' in l]
    print(lab,w,'rc',o['rc'],'wall',o['wall'],'cpu',o['cpu'],'peak',o['anon_peak_GiB'],'|',''.join(t)[:300].strip(),flush=True)
build('nothing-1'); build('nothing-2')
for f in ('ui/fieldvalidity.cpp','ui/mainwindow.cpp','util/json_readers.cpp','poe/types/item.h'):
    s=open(S+f).read(); b=os.path.basename(f).replace('.','_')
    for k in (1,2):
        t=f'inline int edited_{b}_{k}() {{ return {k}; }}\n' if f.endswith('.h') else f'int edited_{b}_{k}() {{ return {k}; }}\n'
        i=s.rfind('#endif') if f.endswith('.h') and '#pragma once' not in s else len(s)
        open(S+f,'w').write(s[:i]+'\n'+t+s[i:]); build(f'{b}-{k}')
    open(S+f,'w').write(s)
