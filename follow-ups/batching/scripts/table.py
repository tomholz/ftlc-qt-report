# table.py: every measured build from raw/*.json: both runs of wall, CPU, summed anonymous memory (GiB)
import collections,glob,json,os,re
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=collections.defaultdict(list)
for f in sorted(glob.glob(H+'/raw/fk-*.json')):
    n=os.path.basename(f)[3:-5]
    if n.endswith(('-obj','-run')): continue
    o=json.load(open(f)); b=f'{H}/raw/fk-{n}-obj.json'; j=json.load(open(b)) if os.path.exists(b) else None; m=re.match(r'(.*)\.(\d)$',n) or re.match(r'(.*?)(\d)$',n)
    T[m[1] if m else n].append(((j or {}).get('wall'),o['wall'],o['cpu']+((j or {}).get('cpu') or 0),max(o['anon_peak_GiB'],(j or {}).get('anon_peak_GiB',0)),o['rc']))
for k,v in T.items(): print(f'{k:28}','|',' / '.join(f'{(a or 0)+w:.1f}' for a,w,*_ in v),'s | main',' / '.join(f'{w:.1f}' for _,w,*_ in v),'| cpu',' / '.join(f'{x[2]:.0f}' for x in v),'| GiB',' / '.join(f'{x[3]:.1f}' for x in v),'' if all(x[4]==0 for x in v) else 'RC!')
