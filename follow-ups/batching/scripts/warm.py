# warm.py <compiler> <out name> <object dir name> <label>: rebuilds of an application built by a.py (batch file <out name>.batch if there is one) after edits.
# Application sources: a writable copy bound over app/src. Qt sources: writable copies of single files bound over the originals, which are never touched.
import json,os,shutil,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=os.path.realpath(H+'/../../forkbuild'); A=B+'/agent'; O=B+'/batch/app'; F,out,D,lab=sys.argv[1:5]; S=A+'/app/src/src/'
QT='<qt>/qtbase/src/'; C=os.environ.get('CMD',A+'/app-cmd-O3.json')
qt=['widgets/itemviews/qabstractitemview.cpp','corelib/time/qdatetime.cpp','network/access/qnetworkaccessmanager.cpp']; cp={}
for f in qt: cp[f]=f'{O}/edit-{lab}/{os.path.basename(f)}'; os.makedirs(os.path.dirname(cp[f]),exist_ok=True); shutil.copy2(QT+f,cp[f])
opt=[f'--batch={O}/{out}.batch'] if os.path.exists(f'{O}/{out}.batch') else []
def build(w):
    n=f'{lab}-{w}'; b=['--bind',A+'/app/src','<qt>/app/src',*[x for f in qt for x in ('--bind',cp[f],QT+f)]]
    r=subprocess.run(['bash','-c',f'. {H}/scripts/app-env.sh; exec python3 {H}/scripts/fk.py {n} "$@"','_',*b,'python3',B+'/batch/bin/app_link.py',F,f'{O}/{out}',f'{O}/{D}','24',*opt],env={**os.environ,'CMD':C,'CAP':'14G','NEED':'9000'},capture_output=True,text=True)
    o=json.loads(r.stdout.strip().split('\n')[-1]); t=[l for l in open(f'{H}/raw/fk-{n}.txt',errors='replace') if 'compiled' in l or 'error' in l]
    print(lab,w,'rc',o['rc'],'wall',o['wall'],'cpu',o['cpu'],'peak',o['anon_peak_GiB'],'|',''.join(t)[:200].strip(),flush=True)
build('nothing-0'); build('nothing-1'); build('nothing-2')
for f,p in [(x,S+x) for x in ('ui/fieldvalidity.cpp','ui/mainwindow.cpp','util/json_readers.cpp','poe/types/item.h')]+[(f,cp[f]) for f in qt]:
    s=open(p).read(); b=os.path.basename(f).replace('.','_')
    for k in (1,2):
        t=f'inline int edited_{b}_{k}() {{ return {k}; }}\n' if f.endswith('.h') else f'int edited_{b}_{k}() {{ return {k}; }}\n'
        if f in qt: i=s.rindex('QT_END_NAMESPACE')
        else: i=s.rfind('#endif') if f.endswith('.h') and '#pragma once' not in s else len(s)
        open(p,'w').write(s[:i]+'\n'+t+s[i:]); build(f'{b}-{k}')
    open(p,'w').write(s)
