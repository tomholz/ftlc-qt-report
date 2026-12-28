# app_scan.py <compiler> <jobs> [file with paths]  (inside the box): every application source on its own, --separate -c; error count by first message
import json,os,re,sys,subprocess,collections,concurrent.futures as cf
F,J=sys.argv[1],int(sys.argv[2]); c=json.load(open('<qt>/scratch/forkbuild/agent/app-cmd.json')); a=c['cmd'][1:]; s=set(c['src']); a=[x for x in a[:a.index('-o')] if x not in s and not x.endswith('.o')]
src=c['src'] if len(sys.argv)<4 else open(sys.argv[3]).read().split()
os.makedirs('/tmp/s',exist_ok=True)
def one(p): r=subprocess.run([F,'--separate','-c',*a,p[1],'-o',f'/tmp/s/{p[0]}.o'],cwd=c['cwd'],env=dict(os.environ,FTLC_JOBS='1'),capture_output=True,text=True); open(f"{sys.argv[4]}/{p[0]}.err","w").write(p[1]+"\n"+r.stderr) if len(sys.argv)>4 and r.stderr else None; return p[1],r.returncode,r.stderr
with cf.ThreadPoolExecutor(J) as p: R=list(p.map(one,enumerate(src)))
bad=[r for r in R if r[1]]; print(len(R),'files',len(bad),'fail'); C=collections.defaultdict(list)
for f,rc,e in bad:
    m=re.search(r'^(\S+?):\d+:\d+: error: (.*)$',e,re.M) or re.search(r'()(.+)',e); C[(rc,m[1].split('/')[-1],m[2][:200])].append(f.split('/')[-1])
for k,v in sorted(C.items(),key=lambda x:-len(x[1])): print(len(v),k,v[:20])
