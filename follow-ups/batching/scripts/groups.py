# groups.py <mode> <out> <sources file> [regex of sources that stay alone]: write a batch file (one line = one group, tab separated, started in line order)
# mode: nK  = groups of K files in command order, never across Qt modules;   eK = K groups of about equal weight, contiguous within a module where possible
# eKb / nKb: the same, weight = bytes of the file (and of the moc output it includes); without b also bytes: no measured times are used, so a user can repeat it
import os,re,sys
mode,out,src=sys.argv[1:4]; alone=re.compile(sys.argv[4]) if len(sys.argv)>4 else None
S=open(src).read().split('\n'); S=[s for s in S if s]
def text(f):
    try: return open(f,errors='replace').read()
    except OSError: return ''
def weight(f):
    t=text(f); n=len(t)
    for m in re.findall(r'^#\s*include\s+"([^"]+\.(?:cpp|moc|inc))"',t,re.M):
        for d in (os.path.dirname(f),''):
            p=os.path.join(d,m)
            if os.path.exists(p): n+=os.path.getsize(p); break
    if '/qmime' in f or 'qrc_' in f or '.rcc/' in f or 'qresource' in f and n>200000: n=min(n,20000)
    return min(n,400000)+15000
module=lambda f: '/'.join(re.sub(r'^.*?/(?:qtbase|build[^/]*)/src/','',f).split('/')[:1 if '/plugins/' not in f else 3]) if re.search(r'/(qtbase|build[^/]*)/src/',f) else '/'.join(f.split('/')[5:7])
solo=[s for s in S if alone and alone.search(s)]; rest=[s for s in S if s not in set(solo)]
rest.sort(key=lambda f: 0) # keep command order
mods={}
for f in rest: mods.setdefault(module(f),[]).append(f)
G=[]; k=int(re.sub(r'\D','',mode)); W={f:weight(f) for f in S}
if os.environ.get('WEIGHTS'):  # measured seconds of an earlier build of single files, in place of bytes
    m={}
    for l in open(os.environ['WEIGHTS']):
        v=l.split(None,10)
        if v[8]=='1': m[v[10].strip()]=float(v[5])+float(v[6])
    W={f:m.get(f,0.3) for f in S}
if mode[0]=='n':
    for v in mods.values(): G+=[v[i:i+k] for i in range(0,len(v),k)]
else:
    flat=[f for v in mods.values() for f in v]; total=sum(W[f] for f in flat); goal=total/k; g=[]; w=0; done=0
    for f in flat:
        if g and w+W[f]/2>goal: G.append(g); done+=w; g=[]; w=0; goal=(total-done)/max(1,k-len(G))
        g.append(f); w+=W[f]
    if g: G.append(g)
G+=[[s] for s in solo]; G.sort(key=lambda g:-sum(W[f] for f in g)*(3 if g[0] in set(solo) else 1))
open(out,'w').write(''.join('\t'.join(g)+'\n' for g in G)); print(f'{mode}: {len(rest)} sources in {len(G)-len(solo)} groups, {len(solo)} alone')
