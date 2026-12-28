# show.py <pkl> [n]: phases, self and inclusive time
import pickle,sys,collections
R=pickle.load(open(sys.argv[1],'rb')); n=int(sys.argv[2]) if len(sys.argv)>2 else 30
c=collections.Counter()
for m,t,g,f in R:
    if m: c[next((x[1] for x in f if x[0].startswith('compile') and 'driver/main.cpp' in x[1]),f[-1][0] )]+=1
    else: c['other threads']+=1
print(c.most_common(20))
