# trim-widgets.py <trimmed Qt folder> <new work folder>: the Widgets program against a trimmed Qt. An edited copy of the kit: feature headers of the trimmed configure, without the sources and moc jobs it no longer has
import json,os,re,shutil,subprocess,sys
D,W=map(os.path.abspath,sys.argv[1:3]); Q='<qt>/'; K=Q+'scratch/report/stage/kit'; A=Q+'scratch/forkbuild/agent/w'; os.makedirs(W)
shutil.copytree(K,W+'/kit')
for x in ('core','gui','widgets'):
    for s in ('','_p'): d='corelib' if x=='core' else x; shutil.copy(f'{D}/src/{d}/qt{x}-config{s}.h',f'{W}/kit/data/generated/src/{d}/')
db=json.loads(subprocess.run(['ninja','-C',D,'-t','compdb'],capture_output=True,text=True).stdout); have={os.path.normpath(os.path.join(e['directory'],e['file'])) for e in db}
m=json.load(open(W+'/kit/data/manifest.json')); gone=[]
def ok(f):
    f=f['wrap'] if isinstance(f,dict) else f; r=f.replace('@qtbase',Q+'qtbase').replace('@build',D)
    if f.startswith('@kit') or (r in have if f.startswith('@qtbase') else os.path.exists(r)): return True
    gone.append(f)
m['sources']=[f for f in m['sources'] if ok(f)]
for t in m['moc']:
    a=t['dir'].replace('@build',D); n=len(t['jobs']); t['jobs']=[j for j in t['jobs'] if os.path.exists(a+'/'+j[0])]; t['compilation']=[c for c in t['compilation'] if os.path.exists(a+'/'+c)]; print(t['dir'],n,'->',len(t['jobs']),'moc jobs')
m['resources']=[r for r in m['resources'] if os.path.exists(r['out'].replace('@build',D))]; json.dump(m,open(W+'/kit/data/manifest.json','w'))
lines=sum(open(f.replace('@qtbase',Q+'qtbase').replace('@build',A+'/build'),'rb').read().count(b'\n') for f in gone); print(len(gone),'sources gone,',lines,'lines:',' '.join(f.split('/')[-1] for f in gone)); json.dump(gone,open(W+'/gone.json','w'))
