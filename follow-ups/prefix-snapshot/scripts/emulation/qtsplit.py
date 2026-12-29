# qtsplit.py <compiler> <outdir> <jobs> <share>  (inside the box): emulate a prefix snapshot per Qt module.
# A: each source of corelib, gui, widgets, network alone, with -MD (instructions + headers read).  B: per module a prefix of the headers that at least <share> of its sources read
# (ordered by mean position, headers that break the prefix dropped), compiled alone 2x.  C: each source behind its module's prefix.  Results: <outdir>/qt.json
import json,os,re,subprocess,sys,collections,concurrent.futures as cf
F,D,J,SH=sys.argv[1:5]; J=int(J); SH=float(SH); os.makedirs(D,exist_ok=True); IC=os.path.dirname(os.path.abspath(__file__))+'/icount'
c=json.load(open('<qt>/scratch/forkbuild/agent/app-cmd-O3.json')); a=c['cmd'][1:]; a=a[:a.index('-o')]; src=set(c['src']); opts=[x for x in a if x not in src and not x.endswith('.o')]
M=['corelib','gui','widgets','network']; S={m:[x for x in a if x in src and f'/qtbase/src/{m}/' in x] for m in M}
e={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}; e['FTLC_JOBS']='1'
def cc(tag,x,extra=[]):
    o=f'{D}/{tag}-{abs(hash(x))}'; r=subprocess.run([IC,o+'.ic',F,'--separate','-c',*opts,*extra,x,'-o',o+'.o'],cwd=c['cwd'],env=e,capture_output=True,text=True,errors='replace')
    n=int(open(o+'.ic').read().split()[0]); os.remove(o+'.ic')
    if os.path.exists(o+'.o'): os.remove(o+'.o')
    return r.returncode,n,r.stderr
def deps(x):
    o=f'{D}/d-{abs(hash(x))}.d'; rc,n,err=cc('a',x,['-MD','-MF',o]); hs=[]
    if os.path.exists(o):
        t=open(o).read().replace('\\\n',' '); hs=[h for h in t.split(':',1)[1].split() if h.endswith('.h')] if ':' in t else []; os.remove(o)
    return x,rc,n,hs
R={}
for m in M:
    with cf.ThreadPoolExecutor(J) as ex: A=list(ex.map(deps,S[m]))
    ok=[r for r in A if r[1]==0]; cnt=collections.Counter(h for r in ok for h in set(r[3])); pos=collections.defaultdict(list)
    for r in ok:
        for i,h in enumerate(r[3]): pos[h].append(i/max(len(r[3]),1))
    hs=sorted([h for h,k in cnt.items() if k>=SH*len(ok)],key=lambda h:sum(pos[h])/len(pos[h])); dropped=[]
    px=f'{D}/prefix-{m}.h'; pc=f'{D}/prefix-{m}.cpp'; open(pc,'w').write(f'#include "{px}"\n')
    for _ in range(150):
        open(px,'w').write('#pragma once\n'+''.join(f'#include "{h}"\n' for h in hs)); rc,n,err=cc('p',pc)
        if rc==0: break
        f=re.search(r'(/\S+?\.h):\d+:\d+: error',err); 
        b=os.path.basename(f.group(1)) if f else None; hit=[h for h in hs if os.path.basename(h)==b]   # the same header under another path, or a part without its own guard
        if not hit: print(m,'prefix fails and the header is not in the list:',err[:400]); break
        for h in hit: hs.remove(h)
        dropped.append(b)
    pn=min(cc('p',pc)[1] for _ in range(2)) if rc==0 else 0
    with cf.ThreadPoolExecutor(J) as ex: C=list(ex.map(lambda x: cc('c',x,['-include',px]),[r[0] for r in ok])) if rc==0 else []
    files=[dict(src=r[0],plain=r[2],behind=(cx[1] if cx[0]==0 else None),err=(None if cx[0]==0 else cx[2].strip().split('\n')[0][-160:])) for r,cx in zip(ok,C)]
    R[m]=dict(sources=len(S[m]),plain_ok=len(ok),headers_seen=len(cnt),prefix_headers=len(hs),dropped=dropped,prefix=pn,files=files); json.dump(R,open(D+'/qt.json','w'))
    g=[f for f in files if f['behind']]; G=1e9
    print(f"{m}: {len(S[m])} sources, {len(ok)} compile alone; prefix {len(hs)} of {len(cnt)} headers ({len(dropped)} dropped) = {pn/G:.2f}; behind the prefix {len(g)} compile; of those: alone {sum(f['plain'] for f in g)/G:.1f}, left after the prefix {sum(f['behind']-pn for f in g)/G:.1f}; not behind: {sum(f['plain'] for f in files if not f['behind'])/G:.1f}",flush=True)
