# lexkernel.py <pkl>... : reading phase by function, and time the main thread spent in the kernel per phase
# (samples are user-space only at 997 Hz, so a longer gap between two samples of a running thread is kernel time or waiting)
import pickle,sys,collections
for p in sys.argv[1:]:
    R=pickle.load(open(p,'rb')); ph=collections.Counter(); gap=collections.Counter(); inc=collections.Counter(); own=collections.Counter(); n=0; dur=1000/997
    for m,t,g,f in R:
        if not m: continue
        k='analysis' if f[-1][0]=='[cut]' or any(x[0]=='Ftl::parse' for x in f) else 'read' if any(x[0]=='Ftl::lex' for x in f) else 'other'
        ph[k]+=1; gap[k]+=max(0,g-dur)
        if k=='read':
            n+=1; own[next((x[0] for x in f if x[2].startswith('front/')),f[0][0])]+=1
            for x in {x[0] for x in f}: inc[x]+=1
    print(p,{k:'user %.1f s, kernel or waiting %.1f s'%(ph[k]*dur/1000,gap[k]/1000) for k in ph})
    print('  read, self incl. helpers:',', '.join('%s %.1f%%'%(a[:70],100*b/n) for a,b in own.most_common(12)))
    print('  read, inclusive:',', '.join('%s %.1f%%'%(a[:60],100*b/n) for a,b in inc.most_common(22)))
