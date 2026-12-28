# app_objects.py <compiler> <out dir> <jobs>  (inside the box): compile the application's 1,153 object sources as separate machine-code objects,
# with the options their old objects recorded; prints failures. The object list for the link goes to <out dir>/list
import json,os,re,subprocess,sys,time,concurrent.futures as cf
F,D,J=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(D,exist_ok=True); U=json.load(open(os.environ.get('OBJECTS','<qt>/scratch/forkbuild/agent/objects.json')))
only=set(sys.argv[4].split(',')) if len(sys.argv)>4 else None
def one(k):
    u=U[k]; pre=u['predefs']; h=f'{D}/{k}.pre.h'
    a=['-fPIC'] if '__pic__' in pre else []
    if 'sspstrong' in u: a.append('-fstack-protector-strong')
    open(h,'w').write(''.join(l+'\n' for l in pre.split('\n') if not re.match(r'#define (__pic__|__PIC__|__SSP_STRONG__|__STRICT_ANSI__) ',l)))
    y=u['mode'][:6]; g='c' if '__STRICT_ANSI__' in pre else 'gnu'
    std='-std=c++20' if u['lang']=='c++' else '-std='+g+{'202311':'23','201112':'11','199901':'99'}[y]
    inc=[x for d in u['incdir'] for x in (['-idirafter',d] if 'sysinclude' in d else ['-I'+d])]
    e=dict(os.environ,FTLC_JOBS='1'); cwd='<qt>/openssl-src/build-fix3' if 'openssl' in u['path'] else '<qt>/build-ftlc24'
    r=subprocess.run([F,'--separate','-c','-O3','-w','--color=never',std,*a,*inc,'-include',h,u['path'],'-o',f'{D}/{k}.o'],env=e,cwd=cwd,capture_output=True,text=True)
    return k,r.returncode,r.stderr
t=time.time(); ks=[k for k in range(len(U)) if not only or str(k) in only]
with cf.ThreadPoolExecutor(J) as p: R=list(p.map(one,ks))
bad=[r for r in R if r[1]]; print(f'{len(R)} objects, {len(bad)} failed, {time.time()-t:.1f} s, {sum(os.path.getsize(f"{D}/{k}.o") for k,c,_ in R if not c)/1e6:.0f} MB')
for k,c,e in bad: print('FAIL',k,U[k]['path'],c,e[:400])
open(D+'/list','w').write('\n'.join(f'{D}/{k}.o' for k in range(len(U))))
