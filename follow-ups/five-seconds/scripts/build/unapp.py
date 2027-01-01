# unapp.py <compiler> <command json in> <map json in> <out base> <n> <jobs>   (inside the box)
# Groups the sources that are not Qt's own (env GROUPRX; default the application, its libraries and QtNetworkAuth) into unity files of n, one prefix
# header per unity file. Each unity file is compiled once as a test: one that fails is split in two, down to single sources, which stay as they were.
# Writes <out base>.json (the command), <out base>-map.json (the prefix map with rows for the unity files) and <out base>-files/.
import json,os,re,subprocess,sys,collections,concurrent.futures as cf
F,C,M,P,n,J=sys.argv[1:7]; n=int(n); J=int(J); c=json.load(open(C)); m=json.load(open(M)); R=[(re.compile(a),h) for a,h in m]
rx=re.compile(os.environ.get('GROUPRX',r'/app/src/src/|/app-libs/|/qtnetworkauth/')); no=re.compile(os.environ.get('NOGROUP',r'/wrap/|modsfilterform|/main\.cpp$'))
a=c['cmd'][1:]; a=a[:a.index('-o')]; s=set(c['src']); flags=[x for x in a if x not in s and not x.endswith('.o')]
def area(x):
    q=re.search(r'/(app/src/src|app-libs/[^/]+|qtnetworkauth)/',x); return q.group(1).replace('/','_').replace('-','_') if q else 'x'
G=collections.OrderedDict()
for x in c['src']:
    if not rx.search(x) or no.search(x) or '/un/' in x: continue
    h=next((h for r,h in R if r.search(x)),'-'); G.setdefault((area(x),h),[]).append(x)
os.makedirs(P+'-files',exist_ok=True); e=dict(os.environ,FTLC_NOCACHE='1',FTLC_JOBS='1'); seq=[0]
def write(k,files):
    seq[0]+=1; u=f'{P}-files/u_{k[0]}_{seq[0]}.cpp'; open(u,'w').write(''.join(f'#include "{f}"\n' for f in files)); return u
def ok(u):
    o=u+'.o'; r=subprocess.run([F,'--separate','-c',*flags,u,'-o',o],cwd=c['cwd'],env=e,capture_output=True,text=True,errors='replace')
    if os.path.exists(o): os.remove(o)
    return r.returncode==0,r.stderr
work=[(k,v[i:i+n]) for k,v in G.items() for i in range(0,len(v),n) if len(v[i:i+n])>1]; done=[]; single=0; why=collections.Counter()
while work:
    us=[write(k,f) for k,f in work]
    with cf.ThreadPoolExecutor(J) as ex: res=list(ex.map(ok,us))
    nxt=[]
    for (k,f),u,(good,err) in zip(work,us,res):
        if good: done.append((k,f,u)); continue
        os.remove(u); q=re.search(r'error: (.{0,70})',err); why[q.group(1) if q else '?']+=1
        if len(f)<=2: single+=len(f); continue
        h=len(f)//2
        for part in (f[:h],f[h:]):
            if len(part)>1: nxt.append((k,part))
            else: single+=1
    work=nxt
inu={x:u for k,f,u in done for x in f}; new=[]; seen=set()
for x in c['src']:
    u=inu.get(x,x)
    if u not in seen: seen.add(u); new.append(u)
i=next(k for k,x in enumerate(c['cmd']) if x in s); d=[x for x in c['cmd'] if x not in s]; d[i:i]=new
json.dump({**c,'src':new,'cmd':d},open(P+'.json','w'))
json.dump([['^'+re.escape(u)+'$',k[1]] for k,f,u in done if k[1]!='-']+m,open(P+'-map.json','w'))
print(f'{sum(len(v) for v in G.values())} sources considered: {sum(len(f) for k,f,u in done)} in {len(done)} unity files, {single} left alone after a failed test; sources now {len(new)}')
for t,k in why.most_common(6): print('  ',k,'x',t)
