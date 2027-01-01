# mkprefix.py <compiler> <outdir> <jobs> <share> <groups.json>  (inside the box): prefix headers per group of sources, from the headers they read.
# groups.json: list of [name, regex, exclude-regex or ""]. A: every source alone with -MD (cached in <outdir>/deps.json). B: per group a prefix of the headers
# that at least <share> of its sources read, ordered by mean position; headers that break the prefix alone are dropped. C: a source in no group gets the
# largest prefix of which it reads at least 85% itself. Writes <outdir>/prefix-<name>.h and <outdir>/map.json ([exact-path regex, header] rows).
import json,os,re,subprocess,sys,collections,concurrent.futures as cf
F,D,J,SH,GJ=sys.argv[1:6]; J=int(J); SH=float(SH); os.makedirs(D,exist_ok=True); G=json.load(open(GJ))
c=json.load(open(os.environ.get('CMD','<qt>/scratch/forkbuild/agent/app-cmd-O3.json'))); a=c['cmd'][1:]; a=a[:a.index('-o')]; src=[x for x in a if x in set(c['src'])]; opts=[x for x in a if x not in set(src) and not x.endswith('.o')]
e={k:v for k,v in os.environ.items()}; e['FTLC_JOBS']='1'; e['FTLC_NOCACHE']='1'
def cc(x,extra=[]):
    o=f'{D}/t-{abs(hash(x))}.o'; r=subprocess.run([F,'--separate','-c',*opts,*extra,x,'-o',o],cwd=c['cwd'],env=e,capture_output=True,text=True,errors='replace')
    if os.path.exists(o): os.remove(o)
    return r.returncode,r.stderr
def deps(x):
    o=f'{D}/d-{abs(hash(x))}.d'; rc,err=cc(x,['-MD','-MF',o]); hs=[]
    if os.path.exists(o):
        t=open(o).read().replace('\\\n',' '); hs=[h for h in t.split(':',1)[1].split() if not h.endswith(('.cpp','.cc','.c'))] if ':' in t else []; os.remove(o)
    return x,rc,hs
dj=D+'/deps.json'
if os.path.exists(dj): A=json.load(open(dj))
else:
    with cf.ThreadPoolExecutor(J) as ex: A=[list(r) for r in ex.map(deps,src)]
    json.dump(A,open(dj,'w'))
H={x:hs for x,rc,hs in A if rc==0}; print(len(src),'sources,',len(H),'compile alone')
M=[]; P={}; used=set()
# a source that uses coroutines can only continue a prefix that does too: such sources form their own group <name>-co
co=lambda x: any(re.search(r'/coroutine$|/qcoro',h) for h in H.get(x,[]))
G2=[]
for name,rx,ex in G:
    S=[x for x in src if re.search(rx,x) and not (ex and re.search(ex,x)) and x in H]
    a_=[x for x in S if co(x)]; b_=[x for x in S if not co(x)]
    if len(a_)>=2 and len(b_)>=2: G2+=[(name,b_),(name+'-co',a_)]
    else: G2.append((name,S))
for name,S0 in G2:
    S=[x for x in S0 if x not in used]; used|=set(S)
    if len(S)<2: print(name,'fewer than 2 sources'); continue
    cnt=collections.Counter(h for x in S for h in set(H[x])); pos=collections.defaultdict(list)
    for x in S:
        for i,h in enumerate(H[x]): pos[h].append(i/max(len(H[x]),1))
    hs=sorted([h for h,k in cnt.items() if k>=SH*len(S)],key=lambda h:sum(pos[h])/len(pos[h])); dropped=[]
    px=f'{D}/prefix-{name}.h'; pc=f'{D}/prefix-{name}.cpp'; open(pc,'w').write(f'#include "{px}"\n'); rc=1
    for _ in range(200):
        open(px,'w').write('#pragma once\n'+''.join(f'#include "{h}"\n' for h in hs)); rc,err=cc(pc)
        if rc==0: break
        f=re.search(r'(/\S+?):\d+:\d+: error',err); b=os.path.basename(f.group(1)) if f else None; hit=[h for h in hs if os.path.basename(h)==b]
        if not hit: print(name,'prefix fails and the header is not in the list:',err[:300]); break
        for h in hit: hs.remove(h)
        dropped.append(b)
    if rc: continue
    P[name]=(px,set(hs)); M+=[['^'+re.escape(x)+'$',px] for x in S]
    print(f'{name}: {len(S)} sources, prefix {len(hs)} of {len(cnt)} headers, dropped {dropped}')
na=re.compile(os.environ.get('NOAUTO','/wrap/|modsfilterform')); left=[x for x in src if x in H and x not in used and not na.search(x)]; n=0
for x in left:
    hx=set(H[x]); best=None
    for name,(px,hs) in P.items():
        if hs and len(hs&hx)>=0.85*len(hs) and (best is None or len(hs)>len(P[best][1])): best=name
    if best: M.append(['^'+re.escape(x)+'$',P[best][0]]); n+=1
print('sources in no group:',len(left),'of which given an existing prefix:',n)
json.dump(M,open(D+'/map.json','w'))
