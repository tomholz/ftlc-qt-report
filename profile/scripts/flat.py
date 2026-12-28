# flat.py <n> <pkl>... : flat profile over whole build and parse+analyse; runs are pooled by averaging shares
import pickle,sys,collections
n=int(sys.argv[1]); C={}; T=collections.Counter(); phases=collections.Counter()
def phase(m,f):
    if not m: return 'other threads'
    if f[-1][0]=='[cut]': return 'parse'
    for x in f:
        if x[0]=='Ftl::parse': return 'parse'
        if x[0]=='Ftl::lex' : return 'lex'
        if x[0]=='IR::optimize': return 'backend'
        if x[0]=='IR::lower': return 'lower'
    return 'rest'
def helper(x): return x[2]=='??' or x[0].startswith(('[kernel','__ftl')) or x[2].startswith(('rt/','support/'))
runs=[pickle.load(open(p,'rb')) for p in sys.argv[2:]]
selfw=collections.Counter(); selfp=collections.Counter(); ownp=collections.Counter(); incp=collections.Counter(); F={}
for R in runs:
    N=len(R); P=[r for r in R if phase(r[0],r[3])=='parse']; NP=len(P)
    for m,t,g,f in R:
        selfw[f[0][0]]+=1/N; phases[phase(m,f)]+=1/N; F[f[0][0]]=f[0][2]
    for m,t,g,f in P:
        selfp[f[0][0]]+=1/NP
        o=next((x for x in f if not helper(x)),f[0]); ownp[o[0]]+=1/NP; F[o[0]]=o[2]
        for a in {x[0]:x[2] for x in f}.items(): incp[a[0]]+=1/NP; F[a[0]]=a[1]
k=100/len(runs); fmt=lambda s:('src/'+F[s] if F.get(s,'?')[0]!='?' else 'library')+':'+s[:110]
print('phases (share of user CPU samples):',', '.join('%s %.1f%%'%(a,v*k) for a,v in phases.most_common()))
for title,c in (('self, whole build, all threads',selfw),('self, parse+analyse',selfp),('self incl. library helpers called directly, parse+analyse',ownp),('inclusive, parse+analyse',incp)):
    print('\n## '+title); s=0
    for a,v in c.most_common(n): s+=v*k; print('%5.2f%%  %s'%(v*k,fmt(a)))
    print('(sum of the above %.1f%%, functions in all: %d)'%(s,len(c)))
