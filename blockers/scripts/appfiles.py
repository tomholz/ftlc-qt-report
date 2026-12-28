# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# appfiles.py <tag> <compiler> <cap GB> <jobs> [regex]: compile the application's own files and its libraries one by one (-c) with the options of the one-command build
import sys,json,subprocess,os,re,collections,concurrent.futures as cf
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Q=os.environ['QT_ROOT']+'/'; tag,cc,cap,jobs=sys.argv[1],os.path.abspath(sys.argv[2]),sys.argv[3],int(sys.argv[4])
d=json.load(open(Q+'scratch/app-cmd.json')); S=[x for x in d['src'] if '/qtbase/' not in x and 'build-ftlc24' not in x and 'onecmd-cache' not in x]
if len(sys.argv)>5: S=[x for x in S if re.search(sys.argv[5],x)]
O=f'{H}/work/app-{tag}'; os.makedirs(O,exist_ok=True)
scrub=lambda s:re.sub('(?i)acquisition','app',s.replace(Q,''))
def one(a):
    i,f=a; o=f'{O}/{i}.o'
    r=subprocess.run(['systemd-run','--user','--scope','-q','-p',f'MemoryMax={cap}G','-p','MemorySwapMax=0','/usr/bin/time','-f','PEAK %M %e',cc,*d['base'],'-c',f,'-o',o],cwd=d['cwd'],capture_output=True,text=True,errors='replace',env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'2'})
    if os.path.exists(o): os.remove(o)
    e=[re.sub(r'\x1b\[[0-9;]*m','',x) for x in r.stderr.split('\n') if re.search(r'error:|capacity',x)]; m=re.findall(r'PEAK (\d+) (\S+)',r.stderr)
    return f,r.returncode,e,m[-1] if m else ('0','0')
with cf.ThreadPoolExecutor(jobs) as ex: R=list(ex.map(one,enumerate(S)))
bad=[x for x in R if x[1]]; print(f'{tag}: {len(R)} files, {len(bad)} fail; largest peak {max(int(x[3][0]) for x in R)>>10} MB')
for f,rc,e,m in bad: print(f'  {scrub(f)} rc {rc}{" (cap "+cap+" GB hit)" if rc in(137,-9,143,-15) else ""} {len(e)} errors, {int(m[0])>>10} MB: '+(scrub(e[0])[-200:] if e else ''))
C=collections.Counter(re.sub(r'^.*?error: ','',scrub(x)) for r in R for x in r[2]); print(len(C),'distinct messages'); 
for k,n in C.most_common(25): print('    ',n,k[:170])
