# tables.py: writes raw/tables.md from raw/app and raw/widgets: the ladder, each change alone, and process size per phase
import glob,re,os,sys; sys.path.insert(0,'scripts'); from sum import read
L=[('oldbase','0.4.28 baseline'),('old4','0.4.28 everything on'),('base','0.5.0 baseline'),('l1','+ speed changes'),('l2','+ delayed bodies'),('l3','+ co_await repair, two template changes'),('l4','+ memory changes = everything on'),('l4s','everything on except delayed bodies')]
S=[(x,x) for x in 'off memo ops coaw arms lower init auto pack lazy access xarms wide link hidden'.split()]
def runs(w,r): return [read(f) for f in sorted(glob.glob(f'raw/{w}/{r}.*.txt'))]
def mem(f): 
    t=open(f,errors='replace').read(); return [re.search(r'^MEM '+k+r' (\d+)',t,re.M) for k in('lexed','parsed','tokens freed','lowered','trees freed','optimized')]
for w in 'app','widgets':
    print(f'\n## {w}\n| | wall | read | analyse | lower | back end | write | peak GiB | 10^9 instr |\n|---|---|---|---|---|---|---|---|---|')
    for r,n in L+S:
        R=runs(w,r)
        if R: print(f'| {n} | '+' | '.join(' / '.join(f%x[k] for x in R) for k,f in(('wall','%.1f'),('lex','%.1f'),('parse','%.1f'),('lower','%.1f'),('opt','%.1f'),('write','%.1f'),('peak','%.2f'),('ins','%.0f')))+' |')
    print('\n| MB after | read | analysed | tokens freed | lowered | trees freed | optimised |\n|---|---|---|---|---|---|---|')
    for r,n in L+S:
        for f in sorted(glob.glob(f'raw/{w}/{r}.1.txt')): print(f'| {n} | '+' | '.join(m[1] if m else '-' for m in mem(f))+' |')
