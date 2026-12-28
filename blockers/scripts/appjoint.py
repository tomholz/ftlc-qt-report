# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# appjoint.py <tag> <compiler>: the application's own files and libraries (no Qt sources) in one command. It cannot link (Qt is missing);
# the point is which front-end errors appear when the files are compiled together. Cap 8 GB.
import sys,json,subprocess,os,re,collections
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Q=os.environ['QT_ROOT']+'/'; tag,cc=sys.argv[1],os.path.abspath(sys.argv[2])
d=json.load(open(Q+'scratch/app-cmd.json')); S=[x for x in d['src'] if '/qtbase/' not in x and 'build-ftlc24' not in x and 'onecmd-cache' not in x]
r=subprocess.run([Q+'scratch/bc/slot','systemd-run','--user','--scope','-q','-p','MemoryMax=8G','-p','MemorySwapMax=0','/usr/bin/time','-f','PEAK %M KB %e s',cc,*d['base'],*S,'-o',f'{H}/work/appjoint-{tag}'],cwd=d['cwd'],capture_output=True,text=True,errors='replace',env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'6','FTLC_UNDEF_STOP':'1'})
t=re.sub('(?i)acquisition','app',re.sub(r'\x1b\[[0-9;]*m','',r.stderr).replace(Q,'')); e=[x for x in t.split('\n') if re.search('error|capacity',x) and 'follow-on' not in x]
u=[x for x in e if re.search('never defined|undefined|no definition',x)]
print(tag,len(S),'files, rc',r.returncode,(re.findall('PEAK.*',t) or [''])[-1],f'| {len(e)} errors, {len(u)} of them undefined functions')
C=collections.Counter(re.sub(r'^\S*?([^/ ]+:\d+):\d+: ',r'\1 ',x)[:230] for x in e if x not in u)
for k,n in C.most_common(30): print('   ',n,k)
