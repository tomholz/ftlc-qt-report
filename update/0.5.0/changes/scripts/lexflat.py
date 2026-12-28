# lexflat.py <pkl> [n]: seconds of samples per phase and the top functions (own time, and own time with library helpers given to their caller) in reading and in analysis
import pickle,sys,collections
R=pickle.load(open(sys.argv[1],'rb')); n=int(sys.argv[2]) if len(sys.argv)>2 else 22; S=1/997
def phase(m,f):
    if not m: return 'other threads'
    if f[-1][0]=='[cut]': return 'analyse'
    for x in f:
        if x[0]=='Ftl::parse': return 'analyse'
        if x[0]=='Ftl::lex': return 'read'
        if x[0]=='IR::optimize': return 'back end'
        if x[0]=='IR::lower': return 'lower'
    return 'rest of the main thread'
def helper(x): return x[2]=='??' or x[0].startswith(('[kernel','__ftl')) or x[2].startswith(('rt/','support/'))
P=collections.defaultdict(list)
for m,t,g,f in R: P[phase(m,f)].append(f)
for k,v in sorted(P.items(),key=lambda x:-len(x[1])): print(f'{len(v)*S:7.2f} s  {k}')
for k in 'read','analyse':
    own=collections.Counter(); inc=collections.Counter(); F={}
    for f in P[k]:
        o=next((x for x in f if not helper(x)),f[0]); own[o[0]]+=1; F[o[0]]=o[2]
        for a,b in {x[0]:x[2] for x in f}.items(): inc[a]+=1; F[a]=b
    N=len(P[k]) or 1
    for t,c in ('own time, library helpers given to their caller',own),('including callees',inc):
        print(f'\n## {k}: {t}'); [print(f'{v*S:6.2f} s {100*v/N:5.1f}%  {F[a]}: {a[:110]}') for a,v in c.most_common(n)]
