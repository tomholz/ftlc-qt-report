#!/usr/bin/env python3
# kidprof.py <perf.data> <lo> <hi> [n]: self and inclusive profile of the threads whose sample count lies in [lo,hi] (the children of a snapshot)
import sys,collections,re,subprocess
P='<qt>/scratch/bc/profile/perf/usr/bin/perf'; lo,hi=int(sys.argv[2]),int(sys.argv[3]); N=int(sys.argv[4]) if len(sys.argv)>4 else 25
raw=subprocess.run([P,'script','-i',sys.argv[1],'-F','tid,ip,sym'],capture_output=True,text=True,errors='replace').stdout
S=[];cur=None
for l in raw.split('\n'):
    if not l.strip(): continue
    if not l.startswith('\t') and not l.startswith(' '*8):
        p=l.split(); cur=(int(p[0]),[]); S.append(cur)
    else:
        p=l.split(None,1); cur[1].append(re.sub(r'\(anonymous\d+\)::','',p[1].strip()).replace('Ftl::','') if len(p)>1 else '?')
by=collections.Counter(t for t,_ in S); print(sorted(by.values(),reverse=True)[:24])
kids={t for t,n in by.items() if lo<=n<=hi}; K=[s for t,s in S if t in kids]; n=len(K); print(len(kids),'threads',n,'samples')
se=collections.Counter(); inc=collections.Counter()
for s in K:
    if not s: continue
    se[s[0]]+=1
    for f in set(s): inc[f]+=1
print('--- self'); [print('%5.1f%% %s'%(100*c/n,f[:120])) for f,c in se.most_common(N)]
print('--- inclusive'); [print('%5.1f%% %s'%(100*c/n,f[:120])) for f,c in inc.most_common(N+12) if c<0.97*n]
