# table.py: the tables of README.md from raw/app and raw/widgets
import glob,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sum import read
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME=dict(old='earlier "fixed" compiler',base='baseline',l1='+ speed changes 04-13',l2='+ delayed bodies (14)',l3='+ co_await repair, glaze patches',l4='+ memory prototypes = everything on',l5='everything on, back end at level 0',
 l4s='everything on except delayed bodies',l4a='everything on except thunk sharing',off='all switches off',coaw='co_await repair',memo='auto-variable memo',glaze='auto-variable memo + pack element',offp='pack element',arms='thunk sharing',lower='lower and free',init='drop initialiser nodes',six='0.4.28 + the six fixes only')
def rows(w,L):
    print('| | wall, s | read, s | analyse, s | lower, s | optimise + generate, s | write, s | peak, GiB | 10^9 instructions |\n|---|---|---|---|---|---|---|---|---|')
    for n in L:
        R=[read(f) for f in sorted(glob.glob(f'{H}/raw/{w}/{n}.[0-9].txt'))]
        if not R: continue
        assert all(r['rc']==0 and r['err']==0 for r in R),n
        j=lambda k,p: ' / '.join(f'{r[k]:.{p}f}' for r in R)
        print(f'| {NAME[n]} | {j("wall",1)} | {j("lex",1)} | {j("parse",1)} | {j("lower",1)} | {j("opt",1)} | {j("write",1)} | {j("peak",2)} | {j("ins",0)} |')
    print()
for w in 'app','widgets':
    print('##',w); rows(w,'old base l1 l2 l3 l4 l5 l4s l4a'.split())
    if w=='app': rows(w,'off coaw memo offp glaze arms lower init'.split())
