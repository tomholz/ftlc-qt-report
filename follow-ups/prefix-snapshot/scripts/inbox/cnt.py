# cnt.py <file>...: print FTLC_COUNT lines with the instructions between marks
import sys
for f in sys.argv[1:]:
  for l in open(f):
    p=l.split()
    if p and p[0] in('child','prefix','alone') and len(p)>6:
        m=[x.split('=') for x in p[7:]]; prev=0; out=[]
        for k,v in m: out.append('%s +%.3f'%(k,(int(v)-prev)/1e9)); prev=int(v)
        print(p[0],'%.3fe9'%(int(p[1])/1e9),'cpu',p[2],'wall',p[3],'rss',int(p[4])//1024,'own',int(p[5])//1024,p[6].split('/')[-1],' '.join(out))
    else: print(l.rstrip()[:200])
