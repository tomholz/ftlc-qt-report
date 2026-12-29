# app_objects.py <compiler> <out dir> <jobs>  (inside the box): the application's object sources as separate machine-code objects, with the options their old objects recorded
# env GROUP=<n>: C++ files with equal options are compiled together, n to an object (the first member's place in the link); QTB: Qt build folder
import collections,json,os,re,subprocess,sys,time,concurrent.futures as cf
F,D,J=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(D,exist_ok=True); U=json.load(open(os.environ.get('OBJECTS','<qt>/scratch/forkbuild/agent/objects.json'))); N=int(os.environ.get('GROUP','0'))
Q=os.environ.get('QTB','<qt>/build-ftlc24')
def one(ks):
    k=ks[0]; u=U[k]; pre=u['predefs']; h=f'{D}/{k}.pre.h'
    a=['-fPIC'] if '__pic__' in pre else []
    if 'sspstrong' in u: a.append('-fstack-protector-strong')
    open(h,'w').write(''.join(l+'\n' for l in pre.split('\n') if not re.match(r'#define (__pic__|__PIC__|__SSP_STRONG__|__STRICT_ANSI__) ',l)))
    y=u['mode'][:6]; g='c' if '__STRICT_ANSI__' in pre else 'gnu'
    std='-std=c++20' if u['lang']=='c++' else '-std='+g+{'202311':'23','201112':'11','199901':'99'}[y]
    inc=[x for d in u['incdir'] for x in (['-idirafter',d] if 'sysinclude' in d else ['-I'+d])]
    e=dict(os.environ,FTLC_JOBS='1'); cwd='<qt>/openssl-src/build-fix3' if 'openssl' in u['path'] else Q
    r=subprocess.run([F,*os.environ.get('MODE','--separate').split(),*(['--batch=-'] if len(ks)>1 else []),'-c','-O3','-w','--color=never',std,*a,*inc,'-include',h,*[U[x]['path'] for x in ks],'-o',f'{D}/{k}.o'],env=e,cwd=cwd,capture_output=True,text=True)
    return ks,r.returncode,r.stderr
jobs=[]; same=collections.defaultdict(list); only=os.environ.get('ONLY'); skip=set()
for k,u in enumerate(U):
    if only and not re.search(only,u['path']+' '.join(u['incdir'])): skip.add(k); continue
    if N and u['lang']=='c++': same[(u['predefs'],tuple(u['incdir']),u['mode'],'sspstrong' in u)].append(k)
    else: jobs.append([k])
for v in same.values(): n=-(-len(v)//N); jobs[:0]=[sorted(sorted(v,key=lambda k:-os.path.getsize(U[k]['path']))[i::n]) for i in range(n)]
t=time.time()
with cf.ThreadPoolExecutor(J) as p: R=list(p.map(one,jobs))
bad=[r for r in R if r[1]]; print(f'{len(U)} sources, {len(R)} objects, {len(bad)} failed, {time.time()-t:.1f} s, {sum(os.path.getsize(f"{D}/{ks[0]}.o") for ks,c,_ in R if not c)/1e6:.0f} MB')
for ks,c,e in bad: print('FAIL',ks,U[ks[0]]['path'],c,e[:600])
first={ks[0] for ks in jobs}; open(D+'/list','w').write('\n'.join(f'{D}/{k}.o' if k in first else ('' if k not in skip else 'old') for k in range(len(U))))
