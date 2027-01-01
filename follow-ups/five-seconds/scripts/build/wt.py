# wt.py <FTLC_COUNT file> <out.json>: CPU seconds per source from a build's counters (heaviest-first ordering for the next build)
import sys,json
w={}
for l in open(sys.argv[1]):
    p=l.split()
    if p and p[0] in('child','alone') and len(p)>6: w[p[6]]=max(w.get(p[6],0),float(p[2]))
json.dump(w,open(sys.argv[2],'w')); print(len(w),'sources')
