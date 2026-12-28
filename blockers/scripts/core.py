# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# core.py <compiler> <outdir> [test...]: run the 19 dumped QtCore commands with one compiler, compare with the g++ programs
import sys,json,subprocess,os,re,collections,concurrent.futures as cf
Q=os.environ['QT_ROOT']; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cc=os.path.abspath(sys.argv[1]); o=os.path.abspath(sys.argv[2]); os.makedirs(o+'/r',exist_ok=True)
T=sys.argv[3:] or sorted(x[:-5] for x in os.listdir(H+'/work/core') if x.endswith('.json'))
def one(t):
    d=json.load(open(f'{H}/work/core/{t}.json')); c=d['cmd']; c[0]=cc; c[c.index('-o')+1]=f'{o}/{t}'
    r=subprocess.run(['systemd-run','--user','--scope','-q','-p','MemoryMax=5G','-p','MemorySwapMax=0',*c],cwd=d['cwd'],capture_output=True,text=True,errors='replace',env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'6'})
    e=[re.sub(r'\x1b\[[0-9;]*m','',x) for x in r.stderr.split('\n') if 'error:' in x]
    open(f'{o}/{t}.log','w').write(r.stderr)
    if r.returncode: return t,f'BUILD rc {r.returncode}, {len(e)} errors',e
    def run(p,w):
        os.makedirs(w,exist_ok=True)
        try: x=subprocess.run([p],cwd=w,capture_output=True,timeout=20); return x.returncode,x.stdout
        except subprocess.TimeoutExpired: return 'timeout',b''
    a,b=run(f'{o}/{t}',f'{o}/r/{t}'),run(f'{Q}/scratch/coreref/{t}',f'{o}/r/{t}.g'); os.remove(f'{o}/{t}')
    return t,'SAME' if a==b and b[1] else f'DIFF rc {a[0]} vs {b[0]}',[]
with cf.ThreadPoolExecutor(int(os.environ.get('PAR','2'))) as ex: R=list(ex.map(one,T))
print(collections.Counter(r[1] for r in R)); E=collections.Counter(re.sub(r'^\S*/qt/','',x)[:220] for r in R for x in r[2])
for t,s,_ in R:
    if s!='SAME': print(' ',t,s)
for e,n in E.most_common(40): print('   ',n,e)
