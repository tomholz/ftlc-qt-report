# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# gcc_cost.py: what GCC spent on the source files that the whole-app ftlc command compiles directly.
# Reads (never runs ninja in) the GCC build folders: build.ninja for source -> object and options, .ninja_log for start/end of each job.
import json,re,os,collections,heapq,sys
Q=os.environ['QT_ROOT']+'/'
d=json.load(open(Q+'scratch/app-cmd.json'))
B=['build-gcc-full','build-gcc','na/gcc','app/gcc']
jobs=collections.defaultdict(list); info={}
for b in B:
    txt=open(Q+b+'/build.ninja').read().replace('$\n',''); src={}
    for m in re.finditer(r'^build ([^:\n]+\.o): (C|CXX)_COMPILER\S* (\S+)(.*?)(?=^build |\Z)',txt,re.M|re.S):
        f=re.search(r'^  FLAGS = (.*)$',m[4],re.M); s=m[3]
        if not os.path.isabs(s): s=Q+b+'/'+s
        src[m[1]]=(os.path.realpath(s),(re.findall(r'-O\w',f[1]) or ['none'])[-1] if f else '?')
    last={}
    for l in open(Q+b+'/.ninja_log'):
        p=l.rstrip('\n').split('\t')
        if len(p)==5 and p[3] in src: last[p[3]]=(int(p[0]),int(p[1]),int(p[2]))
    info[b]=(len(src),len(last))
    for o,(s,e,t) in last.items(): jobs[src[o][0]].append((e-s,s,e,t,b,o,src[o][1]))
MAP=[('build-ftlc24/','build-gcc-full/'),('app/ftlc3/','app/gcc/'),('na/ftlc/','na/gcc/')]
hit=[];miss=[];multi=0
for f in d['src']:
    g=f
    if '/onecmd-cache/' in f and '/wrap/' in f: g=re.search(r'#include "([^"]+)"',open(f).read())[1]
    for a,b in MAP: g=g.replace(Q+a,Q+b)
    c=[j for j in jobs.get(os.path.realpath(g),[]) if 'Bootstrap' not in j[5]]
    if not c: miss.append(g.replace(Q,'')); continue
    k={x:i for i,x in enumerate(B)}; c.sort(key=lambda j:(k[j[4]],j[0])); multi+=len(c)>1; hit.append((g,c[0]))
def wall(t,n=24):  # longest job first on n CPUs
    h=[0]*n
    for x in sorted(t,reverse=True): heapq.heappush(h,heapq.heappop(h)+x)
    return max(h)/1000
print('objects in build.ninja / with a log entry:',info)
print(f'direct sources {len(d["src"])}, matched {len(hit)}, not matched {len(miss)}, matched to more than one object {multi}')
print('not matched:',*miss,sep='\n  ')
tot=0
for b in B:
    t=[j for _,j in hit if j[4]==b]
    if not t: continue
    print(f'{b:16s} files {len(t):4d}  job seconds {sum(j[0] for j in t)/1000:7.1f}  longest {max(j[0] for j in t)/1000:5.1f}  options {dict(collections.Counter(j[6] for j in t))}')
T=[j[0] for _,j in hit]; print(f'all: job seconds {sum(T)/1000:.1f}; / 24 = {sum(T)/24000:.1f}; packed on 24 CPUs {wall(T):.1f} s; longest job {max(T)/1000:.1f} s')
n=lambda fs: sum(open(f,'rb').read().count(b'\n') for f in fs)
L=n([g for g,_ in hit]); La=n(d['src']); print(f'lines in the matched files {L}, in all direct sources {La} (without headers)')
# how many jobs ran at the same time while GCC built each folder: each job's seconds are only as good as the machine was free
for b in B:
    J=[j for v in jobs.values() for j in v if j[4]==b]
    if not J: continue
    ev=collections.defaultdict(list)
    for j in J: ev[round((j[3]/1e6-j[2])/1e3,-1)].append(j)
    print(b,'jobs in log',len(J),'job seconds',round(sum(j[0] for j in J)/1000,1),'log end of last job, s',round(max(j[2] for j in J)/1000,1))
