# users.py <header, relative to app/src/src>: application sources that include it, directly or not, as a colon list in command order
import json,os,re,sys
H='<qt>/scratch/report/warm'
src=[x.replace('/qt/app/','/qt/scratch/report/warm/app/') for x in json.load(open('<qt>/scratch/app-cmd.json'))['src'] if '/qt/app/' in x]
cmd=json.load(open('<qt>/scratch/app-cmd.json'))['cmd']
inc=[H+'/app/src/src']+[x[2:].replace('/qt/app/','/qt/scratch/report/warm/app/') for x in cmd if x.startswith('-I') and '/qt/app/' in x]
memo={}
def deps(f):
    if f in memo: return memo[f]
    memo[f]=s={f}
    try: t=open(f,errors='replace').read()
    except OSError: return s
    for n in re.findall(r'^\s*#\s*include\s*[<"]([^>"]+)',t,re.M):
        for d in [os.path.dirname(f)]+inc:
            p=os.path.normpath(os.path.join(d,n))
            if os.path.isfile(p): s|=deps(p); break
    return s
# (cycles are cut by the guard: repeat until stable)
for _ in range(3):
    old={k:set(v) for k,v in memo.items()}; memo2=memo; memo={}
    for f in src: deps(f)
h=os.path.normpath(H+'/app/src/src/'+sys.argv[1])
u=[f for f in src if h in deps(f)]
print(len(u),'of',len(src),file=sys.stderr); print(':'.join(u))
