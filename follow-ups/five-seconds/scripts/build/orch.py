# orch.py <plan|prefix|build> ...   (inside the box)
#   plan   <specs.json>                          groups of sources with one set of options each: "main" (the application's command, env CMD) and one
#                                                per option set of the 1,153 object sources (forkbuild/agent/objects.json)
#   prefix <compiler> <specs.json> <dir> <jobs>  prefix headers for the C++ object groups with 8 or more sources (main's come from mkprefix.py: env MAINMAP)
#   build  <compiler> <specs.json> <out> <jobs>  every group at once as `ftlc --separate` with FTLC_SEP_NOLINK, all sharing one pool of <jobs> slots; then one link
import json,os,re,subprocess,sys,time,hashlib,collections,select,threading,concurrent.futures as cf
A='<qt>/scratch/forkbuild/agent/'; mode=sys.argv[1]
def load_main():
    c=json.load(open(os.environ.get('CMD',A+'app-cmd-O3.json'))); a=c['cmd'][1:]; a=a[:a.index('-o')]; s=set(c['src'])
    return c,a,s
if mode=='plan':
    c,a,s=load_main(); U=json.load(open(os.environ.get('OBJECTS',A+'objects.json'))); D=os.path.dirname(os.path.abspath(sys.argv[2]))
    specs=[dict(name='main',cwd=c['cwd'],flags=[x for x in a if x not in s and not x.endswith('.o')],sources=[x for x in a if x in s],lang='c++',objs=[])]
    g=collections.OrderedDict()
    for k,u in enumerate(U):
        pre=''.join(l+'\n' for l in u['predefs'].split('\n') if not re.match(r'#define (__pic__|__PIC__|__SSP_STRONG__|__STRICT_ANSI__) ',l))
        f=['-fPIC'] if '__pic__' in u['predefs'] else []
        if 'sspstrong' in u: f.append('-fstack-protector-strong')
        y=u['mode'][:6]; gn='c' if '__STRICT_ANSI__' in u['predefs'] else 'gnu'
        std='-std=c++20' if u['lang']=='c++' else '-std='+gn+{'202311':'23','201112':'11','199901':'99'}[y]
        inc=[x for d in u['incdir'] for x in (['-idirafter',d] if 'sysinclude' in d else ['-I'+d])]
        cwd='<qt>/openssl-src/build-fix3' if 'openssl' in u['path'] else '<qt>/build-ftlc24'
        key=hashlib.md5(json.dumps([pre,f,std,inc,cwd,u['lang']]).encode()).hexdigest()[:10]
        if key not in g:
            h=f'{D}/pre-{key}.h'; open(h,'w').write(pre)
            g[key]=dict(name='o-'+key,cwd=cwd,flags=['-O3','-w','--color=never',std,*f,*inc,'-include',h],sources=[],lang=u['lang'],objs=[])
        g[key]['sources'].append(u['path']); g[key]['objs'].append(k)
    uo=os.environ.get('UNITY_OBJ')
    if uo:
        rx,n=uo.rsplit(':',1); n=int(n); os.makedirs(D+'/unity',exist_ok=True)
        for sp in g.values():
            if sp['lang']!='c++' or len(sp['sources'])<2*n or not re.search(rx,sp['sources'][1]): continue
            S,O=sp['sources'],sp['objs']; S2=[]; O2=[]
            for i in range(0,len(S),n):
                u=f"{D}/unity/{sp['name']}_{i//n}_{n}.cpp"; open(u,'w').write(''.join(f'#include "{f}"\n' for f in S[i:i+n])); S2.append(u); O2.append(O[i:i+n])
            sp['sources'],sp['objs']=S2,O2
    specs+=list(g.values()); json.dump(specs,open(sys.argv[2],'w'))
    print(len(specs),'groups;',sum(1 for x in specs if len(x['sources'])==1),'with one source; C++ object groups:',[(x['name'],len(x['sources'])) for x in specs[1:] if x['lang']=='c++'])
    sys.exit(0)
F,SP=sys.argv[2],sys.argv[3]; specs=json.load(open(SP)); J=int(sys.argv[5])
env0={k:v for k,v in os.environ.items()}; env0['FTLC_NOCACHE']='1'
if mode=='prefix':
    D=sys.argv[4]; os.makedirs(D,exist_ok=True); SH=float(os.environ.get('SHARE','0.2')); e=dict(env0,FTLC_JOBS='1')
    # FEEDBACK=<out dir of a build run with FTLC_PREFIX_LOG=1>: sources that build sent back because they change a macro
    # are grouped by that macro and get a prefix of their own, made from what they include first
    MIS={}
    if os.environ.get('FEEDBACK'):
        import glob
        for g in glob.glob(os.environ['FEEDBACK']+'/*.log'):
            for q in re.finditer(r"--prefix: '([^']+)' is compiled alone: .*?changes the macro '(\w+)'",open(g,errors='replace').read()): MIS[q.group(1)]=q.group(2)
    def lead(x):
        # the #define lines a C source has before its first #include: its headers are read with these in force
        d=[]; txt=re.sub(r'/\*.*?\*/',' ',open(x,errors='replace').read(),flags=re.S)
        for l in txt.split('\n'):
            t=l.strip()
            if not t or t.startswith('//'): continue
            if re.match(r'#\s*include\b',t): break
            q=re.match(r'#\s*define\s+(\w+)\s*(.*)$',t)
            if q: d.append(f'#define {q.group(1)} {q.group(2)}'.rstrip()); continue
            return None          # anything else before the first #include: no prefix for this source
        return tuple(d)
    for sp in specs[1:]:
        if (sp['lang']!='c++' and not os.environ.get('PREFIX_C')) or len(sp['sources'])<8 or sp.get('prefix'): continue
        def cc(x,extra=[]):
            o=f'{D}/t-{abs(hash(x))}.o'; r=subprocess.run([F,'--separate','-c',*sp['flags'],*extra,x,'-o',o],cwd=sp['cwd'],env=e,capture_output=True,text=True,errors='replace')
            if os.path.exists(o): os.remove(o)
            return r.returncode,r.stderr
        def deps(x):
            o=f'{D}/d-{abs(hash(x))}.d'; rc,err=cc(x,['-MD','-MF',o]); hs=[]
            if os.path.exists(o):
                t=open(o).read().replace('\\\n',' '); hs=[os.path.normpath(os.path.join(sp['cwd'],h)) for h in t.split(':',1)[1].split() if not h.endswith(('.cpp','.cc','.c'))] if ':' in t else []; os.remove(o)
            return x,rc,hs
        with cf.ThreadPoolExecutor(J) as ex: R=list(ex.map(deps,sp['sources']))
        H={x:hs for x,rc,hs in R if rc==0}; own=sp['flags'][sp['flags'].index('-include')+1]; ext='.cpp' if sp['lang']=='c++' else '.c'
        sub=collections.OrderedDict()
        for x in H: sub.setdefault((lead(x) if sp['lang']=='c' else (),MIS.get(x,'')),[]).append(x)
        sp['prefix']={}; rep=[]
        for gi,((sig,mis),S) in enumerate(sub.items()):
            if sig is None or len(S)<8: rep.append(f'{len(S)} left'); continue
            cnt=collections.Counter(h for x in S for h in set(H[x])); pos=collections.defaultdict(list)
            for x in S:
                for i,h in enumerate(H[x]): pos[h].append(i/max(len(H[x]),1))
            hs=sorted([h for h,k in cnt.items() if k>=SH*len(S) and h!=own],key=lambda h:sum(pos[h])/len(pos[h])); dropped=[]
            px=f"{D}/prefix-{sp['name']}-{gi}.h"; pc=f"{D}/prefix-{sp['name']}-{gi}{ext}"; rc=1
            for _ in range(300):
                body=''.join(l+'\n' for l in sig)+''.join(f'#include "{h}"\n' for h in hs)
                open(px,'w').write('#pragma once\n'+body)
                # the test reads every header a second time: one without a guard fails here and leaves the prefix
                open(pc,'w').write(f'#include "{px}"\n'+''.join(f'#include "{h}"\n' for h in hs)); rc,err=cc(pc)
                if rc==0: break
                f=re.search(r'(/\S+?):\d+:\d+: error',err); b=os.path.basename(f.group(1)) if f else None; hit=[h for h in hs if os.path.basename(h)==b]
                if not hit and b: hit=[h for h in hs if re.search(r'#\s*include\s*["<][^">]*\b'+re.escape(b)+'[">]',open(h,errors='replace').read())]
                if not hit: rep.append(f'prefix {gi} fails: '+err[:120].replace('\n',' ')); break
                for h in hit: hs.remove(h)
                dropped.append(b)
            if rc==0 and hs:
                for x in S: sp['prefix'][x]=px
                rep.append(f'{len(S)} sources, {len(sig)} defines, {len(hs)} headers, dropped {len(dropped)}')
            else: rep.append(f'{len(S)} left')
        print(f"{sp['name']} ({sp['lang']}, {len(sp['sources'])}): "+'; '.join(rep),flush=True)
    json.dump(specs,open(SP,'w')); sys.exit(0)
# build
if os.environ.get('NOTHP'):
    import ctypes; ctypes.CDLL(None).prctl(41,1,0,0,0)
out=sys.argv[4]; os.makedirs(out,exist_ok=True); t0=time.monotonic()
r,w=os.pipe(); os.write(w,b'x'*J); os.set_inheritable(r,True); os.set_inheritable(w,True)
env=dict(env0,FTLC_JOBS=str(J),FTLC_SLOTS=f'{r},{w}')
# LIGHT=1: the groups of small C sources run in a pool of their own at idle priority (chrt -i 0): they take the cores the
# long C++ compiles leave free, at the start while prefixes are parsed and at the end, when few long compiles are left
LIGHT=os.environ.get('LIGHT'); r2=w2=None
if LIGHT:
    r2,w2=os.pipe(); os.write(w2,b'x'*J); os.set_inheritable(r2,True); os.set_inheritable(w2,True)
mm=[(re.compile(a),h) for a,h in json.load(open(os.environ['MAINMAP']))] if os.environ.get('MAINMAP') else []
def take():
    while True:
        try:
            if os.read(r,1): return
        except BlockingIOError: select.select([r],[],[],0.002)
if os.environ.get('OL'):
    for sp in specs: sp['flags']=[os.environ['OL'] if x=='-O3' else x for x in sp['flags']]
procs=[]; single=[]; WT=json.load(open(os.environ['WEIGHTS'])) if os.environ.get('WEIGHTS') else {}
specs.sort(key=lambda sp:-max([WT.get(x,0) for x in sp['sources']]+[0]))
for sp in specs:
    if WT:
        od=sorted(range(len(sp['sources'])),key=lambda i:-WT.get(sp['sources'][i],0)); sp['sources']=[sp['sources'][i] for i in od]
        if sp['objs']: sp['objs']=[sp['objs'][i] for i in od]
    S=sp['sources']
    if len(S)==1 and sp['name']!='main': single.append(sp); continue
    args=[]; cur=None; pm=sp.get('prefix',{})
    for x in S:
        h=(next((h for a,h in mm if a.search(x)),'-') if sp['name']=='main' else pm.get(x,'-')) if (mm or pm) else None
        if h is not None and h!=cur: args.append('--prefix='+h if h!='-' else '--no-prefix'); cur=h
        args.append(x)
    lst=f"{out}/{sp['name']}.list"; log=open(f"{out}/{sp['name']}.log",'w')
    light=LIGHT and sp['lang']=='c'
    p=subprocess.Popen([*(['chrt','-i','0'] if light else []),F,'--separate',*sp['flags'],*args,'-o',f"{out}/{sp['name']}"],cwd=sp['cwd'],env=dict(env,FTLC_SEP_NOLINK=lst,**({'FTLC_SLOTS':f'{r2},{w2}'} if light else {})),stdout=log,stderr=log,pass_fds=(r2,w2) if light else (r,w))
    procs.append((sp,p,lst))
def one(sp):
    take()
    try:
        o=f"{out}/{sp['name']}.o"; q=subprocess.run([F,'--separate','-c',*sp['flags'],sp['sources'][0],'-o',o],cwd=sp['cwd'],env=dict(env0,FTLC_JOBS='1'),capture_output=True,text=True)
        return sp,q.returncode,q.stderr,o
    finally: os.write(w,b'x')
with cf.ThreadPoolExecutor(max(1,len(single))) as ex: SR=list(ex.map(one,single))
bad=0; objof={}; mainobj={}; runtime=None
ends={}
def waiter(sp,p): p.wait(); ends[sp['name']]=time.monotonic()-t0
th=[threading.Thread(target=waiter,args=(sp,p)) for sp,p,lst in procs]; [t.start() for t in th]; [t.join() for t in th]
print('groups that ended last:',', '.join('%s (%d sources) %.2f s'%(n,len(next(x for x in specs if x['name']==n)['sources']),t) for n,t in sorted(ends.items(),key=lambda x:-x[1])[:5]))
for sp,p,lst in procs:
    rc=p.wait()
    if rc or not os.path.exists(lst): bad+=1; print('FAILED',sp['name'],rc,open(f"{out}/{sp['name']}.log").read()[-600:]); continue
    L=[l for l in open(lst).read().split('\n') if l]
    if L[-1].startswith('runtime '):
        if sp['name']=='main': runtime=L[-1][8:]
        L=L[:-1]
    if sp['name']=='main': mainobj=dict(zip(sp['sources'],L))
    else:
        for ks,o in zip(sp['objs'],L):
            for k in (ks if isinstance(ks,list) else [ks]): objof[k]=o
for sp,rc,err,o in SR:
    if rc: bad+=1; print('FAILED',sp['name'],sp['sources'][0],err[-400:])
    objof[sp['objs'][0]]=o
t1=time.monotonic()
if bad: print(bad,'groups failed'); sys.exit(1)
c,a,s=load_main(); link=[]; k=0
for x in a:
    if x.endswith('.o'): link.append(objof[k]); k+=1
    elif x in s: link.append(mainobj[x])
    else: link.append(x)
if runtime: link.append(runtime)
seen=set(); link=[x for x in link if not (x.endswith('.o') and x in seen) and not seen.add(x)]
q=subprocess.run([F,'--separate','--time',*link,'-o',out+'/app'],cwd=c['cwd'],env=dict(env0,FTLC_JOBS=str(J)),capture_output=True,text=True)
t2=time.monotonic(); print(q.stdout[-300:],q.stderr[-500:]); print(f'compile {t1-t0:.2f} s, link {t2-t1:.2f} s, total {t2-t0:.2f} s, rc {q.returncode}')
sys.exit(q.returncode)
