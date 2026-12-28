# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# table.py alone|cum: markdown tables from raw/widgets (rounds 3 and 4, quiet machine; with the word all: every round)
import glob,re,os,sys
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def runs(n):
    r=[]
    for k in (range(1,9) if 'all' in sys.argv else (3,4)):
        f=f'{P}/raw/widgets/{n}.{k}.txt'
        if not os.path.exists(f): continue
        t=open(f).read()
        if 'WALL' not in t: continue
        g=lambda p:float(re.search(p,t)[1])
        r.append(dict(wall=g(r'WALL ([\d.]+)'),lex=g(r'lex \+ preprocess\s+([\d.]+)')/1e6,parse=g(r'parse \+ sema\s+([\d.]+)')/1e6,peak=g(r'PEAK (\d+)')/1048576,ins=g(r'instructions/u (\d+)')/1e9,cyc=g(r'cycles/u (\d+)')/1e9,sha=re.search(r'sha256 (\w{8})',t)[1],rc=g(r'^rc (\d+)' if t.startswith('rc') else r'\nrc (\d+)')))
    return r
def row(label,n,base,extra=''):
    r=runs(n); 
    if not r: return f'| {label} | (no run) |'
    j=lambda k,p=1:' / '.join(f'{x[k]:.{p}f}' for x in r)
    b=sum(x['ins'] for x in base)/len(base); i=sum(x['ins'] for x in r)/len(r)
    return f"| {label} | {j('wall')} | {j('lex')} | {j('parse')} | {j('peak',2)} | {j('ins',0)} | {100*(i/b-1):+.1f}% | {' '.join(sorted({x['sha'] for x in r}))} |{extra}"
L={'HDR':'04 header-memo','INDEX':'05 operator-index','MEMO':'06 operator-result-memo','SCR':'07 scratch-release','ACC':'08 friend-access','ARMS':'09 virtual-dispatcher-cases','WIDE':'10 wide-dispatcher-once','HFR':'11 hidden-friends','SIG':'12 signature-hash','LINK':'13 lazy-link-key','LAZY':'14 delayed-bodies','LVL':'15 level-switch (level 0)'}
H='| | wall, s | read + preprocess, s | parse + analysis, s | peak, GiB | 10^9 instructions | instructions vs baseline | sha256 of the program |\n|---|---|---|---|---|---|---|---|'
if sys.argv[1]=='alone':
    b=runs('base'); print(H); print(row('baseline (01 only)','base',b))
    for k,v in L.items(): print(row(v,'a-'+k,b))
    print(row('14 with 11 (FTLC_LAZYALL=3)','o-LAZY3',b)); print(row('the same + optional token check','o-CHECK',b))
else:
    b=runs('base-cum')+runs('base-cum2'); print(H); print(row('baseline, before','base-cum',b)); print(row('baseline, after','base-cum2',b))
    for f in sorted(glob.glob(P+'/work/cc/q*')):
        n=os.path.basename(f); k=n[4:]
        if k in L: print(row('+ '+L[k],n,b))
    print(row('combined compiler, same switches as row 14','all-m28',b))
