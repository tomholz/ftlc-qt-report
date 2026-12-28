# threads.py <pkl>... : mean number of threads running user code in each phase of the main thread
import pickle,sys,collections
def ph(f):
    if f[-1][0]=='[cut]': return 'parse + analyse'
    for x in f:
        if x[0]=='Ftl::parse': return 'parse + analyse'
        if x[0]=='Ftl::lex': return 'read'
        if x[0]=='Ftl::IR::optimize': return 'optimise + generate'
        if x[0]=='Ftl::IR::lower': return 'lower'
for p in sys.argv[1:]:
    R=pickle.load(open(p,'rb')); T=collections.defaultdict(list)
    for m,t,g,f in R:
        if m and ph(f): T[ph(f)].append(t)
    for k,v in T.items():
        a,b=min(v),max(v); n=sum(a<=t<=b for m,t,g,f in R); print('%s %-20s %5.1f s wall, %6.1f s user CPU in all threads, %.1f threads'%(p,k,b-a,n/997,n/997/max(b-a,.001)))
