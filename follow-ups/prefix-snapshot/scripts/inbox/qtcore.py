# qtcore.py <compiler> <work dir> <prefix header> <jobs> [filter, default /qtbase/src/corelib/]   (inside the box)
# One Qt module's own sources (those of the application's command whose path contains the filter) with the module's precompiled-header
# file as prefix:  1. each source alone with the prefix as forced include (which ones compile at all),  2. all without prefix (today),
# 3. through the snapshot,  4. plain with the prefix (reference), byte comparison of 3 and 4. Instructions from FTLC_COUNT lines.
import sys; sys.path.pop(0)   # grp.py beside this script must not hide the standard module of that name
import json,os,subprocess,statistics as st
from concurrent.futures import ThreadPoolExecutor
F,W,pre,J=sys.argv[1:5]; flt=sys.argv[5] if len(sys.argv)>5 else '/qtbase/src/corelib/'
B=os.path.dirname(os.path.abspath(__file__)); os.makedirs(W,exist_ok=True)
c=json.load(open(os.environ.get('CMD','<qt>/scratch/forkbuild/agent/app-cmd-O3.json')))
srcs=[s for s in c['src'] if flt in s]; cxx=[s for s in srcs if not s.endswith('.c')]
print(len(srcs),'sources,',len(cxx),'C++'); sys.stdout.flush()
env={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}; env['SOURCE_DATE_EPOCH']='1700000000'; env['FTLC_JOBS']=J
def one(s):
    r=subprocess.run(['python3',B+'/cc1.py',F,s,W+'/one-%d.o'%srcs.index(s),'--prefix='+pre],env=env,capture_output=True,text=True)
    return s,r.returncode,(r.stdout+r.stderr).strip().splitlines()
with ThreadPoolExecutor(int(J)) as ex: res=list(ex.map(one,cxx))
bad=[s for s,rc,_ in res if rc]
with open(W+'/alone-fail.txt','w') as f:
    for s,rc,o in res:
        if rc: f.write(s+'\n  '+'\n  '.join(o[:6])+'\n')
print(len(bad),'of',len(cxx),'C++ sources do not compile with the prefix as forced include (listed in alone-fail.txt); they get --no-prefix'); sys.stdout.flush()
def run(tag,p,how=None):
    cf=W+'/count-'+tag+'.txt'
    if os.path.exists(cf): os.unlink(cf)
    lst=W+'/'+tag+'.lst'; open(lst,'w').write('\n'.join(('!' if (s in bad or s.endswith('.c')) and p!='-' else '')+s for s in srcs)+'\n')
    e=dict(env,FTLC_COUNT=cf,FTLC_PREFIX_LOG='1',ERRLINES='12')
    if how: e['FTLC_PREFIX']=how
    r=subprocess.run(['python3',B+'/grp.py',F,W+'/'+tag,p,'@'+lst],env=e,capture_output=True,text=True)
    print('==',tag,(r.stdout+r.stderr).strip()[:1500]); rows={}
    for l in open(cf):
        q=l.split(); rows.setdefault(q[0],[]).append((int(q[1]),float(q[2]),int(q[4]),int(q[5]),q[6]))
    for k,v in rows.items():
        n=[x[0] for x in v]; print('   %-6s %4d  sum %8.3fe9  median %.3fe9  max %.3fe9  cpu sum %.1f s  rss median %d MB  private median %d MB'%(k,len(v),sum(n)/1e9,st.median(n)/1e9,max(n)/1e9,sum(x[1] for x in v),st.median(x[2] for x in v)//1024,st.median(x[3] for x in v)//1024))
    print('   all    sum %.3fe9, objects %d'%(sum(x[0] for v in rows.values() for x in v)/1e9,len([f for f in os.listdir(W+'/'+tag+'.ftlc') if f.endswith('.o')]))); sys.stdout.flush()
    return rows
run('today','-'); run('snap',pre); run('plain',pre,'plain')
a=W+'/plain.ftlc'; b=W+'/snap.ftlc'; same=diff=0
for f in sorted(os.listdir(a)):
    if not f.endswith('.o'): continue
    if os.path.exists(b+'/'+f) and open(a+'/'+f,'rb').read()==open(b+'/'+f,'rb').read(): same+=1
    else: diff+=1; print('DIFF',f)
print('plain against snapshot objects: same',same,'differ',diff)
