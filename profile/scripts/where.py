# where.py <tagged pkl>... : splits analysis time by place: function bodies / declarations / end of file / rest.
import pickle,sys,collections,re,os
OWN1=os.environ.get('OWN1','std+system')
sys.path.insert(0,sys.path[0]); from groups import parse,group
KN=['namespace/extern block','template','class','enum','using/typedef','empty','function/variable/other','-']; ON=['Qt',OWN1,'other','ftlc library']
BODY=re.compile(r'Parser::body_tag_(\d+)$'); TOP=re.compile(r'Parser::top_tag_(\d+)$'); INST=re.compile(r'Parser::inst_tag_(\d+)$')
runs=[]
def place(f):
    # outermost body frame decides that a sample is "in a body"; the innermost one names the owner
    b=None;t=None;i=None
    names=[x[0] for x in f]
    for n in names:
        if b is None and (m:=BODY.search(n)): b=int(m[1])
        if t is None and (m:=TOP.search(n)): t=int(m[1])
        if i is None and (m:=INST.search(n)): i=int(m[1])
    return b,t,i,names
tabs=collections.defaultdict(lambda: collections.defaultdict(list))
R=[]
for p in sys.argv[1:]: R.append([(place(r[3]),r[3]) for r in pickle.load(open(p,'rb')) if parse(r)])
def table(title,fn,total=True):
    cs=[]
    for P in R:
        c=collections.Counter()
        for pl,f in P:
            k=fn(pl,f)
            if k: c[k]+=100/len(P)
        cs.append(c)
    print('\n## '+title); keys=sorted(set().union(*cs),key=lambda k:-sum(c[k] for c in cs))
    for k in keys:
        v=[c[k] for c in cs]
        if sum(v)/len(v)>=0.15: print('%5.1f%%  (%s)  %s'%(sum(v)/len(v),' '.join('%.1f'%x for x in v),k))
    print('%5.1f%%  sum'%(sum(sum(c.values()) for c in cs)/len(cs)))
DISP=('Parser::build_fn_dispatchers','Parser::finish_polymorphism','Parser::build_fp_wide')
def big(pl,f):
    b,t,i,n=pl
    if b is not None or 'Parser::parse_lazy_body' in n: return 'inside function bodies'
    if 'Parser::finish_polymorphism' in n: return 'dispatchers: virtual calls'
    if any(x in n for x in DISP): return 'dispatchers: function pointers'
    if n[-1]=='[cut]' and t is None: return 'stack cut off (deep nesting: function bodies or instances)'
    if t is not None: return 'declarations, '+('repeated from an earlier file' if t&1 else 'seen for the first time')
    if 'Parser::parse_lazy' in n: return 'set-up and tear-down around a queued body'
    if 'Parser::end_translation_unit' in n: return 'end of each file (other)'
    if 'Parser::finish_exceptions' in n: return 'end of program: can this function throw'
    if 'Ftl::strip_attributes' in n: return 'before parsing: attributes'
    if 'Parser::run' in n: return 'end of program and top loop (other)'
    return 'parser set-up and other'
table('Analysis time by place',big)
out=lambda pl,f: big(pl,f).startswith('declarations')
table('Declarations outside bodies: kind, owner, first or repeat',lambda pl,f: out(pl,f) and '%-24s %-12s %s'%(KN[pl[1]>>3],ON[pl[1]>>1&3],'repeat' if pl[1]&1 else 'first'))
table('Declarations outside bodies: owner and first/repeat',lambda pl,f: out(pl,f) and '%-12s %s'%(ON[pl[1]>>1&3],'repeat' if pl[1]&1 else 'first'))
table('Declarations outside bodies: is it inside a class template instantiation',lambda pl,f: out(pl,f) and ('instantiating a class template of '+ON[pl[2]] if pl[2] is not None else 'the declaration itself'))
for r in (0,1): table('Declarations outside bodies, %s: activity'%('repeated' if r else 'first time'),lambda pl,f: out(pl,f) and (pl[1]&1)==r and group(f))
table('Function bodies: owner of the innermost body',lambda pl,f: big(pl,f)=='inside function bodies' and pl[0] is not None and '%-12s %s'%(ON[pl[0]>>1],'template instance' if pl[0]&1 else 'ordinary function'))
table('Function bodies: activity',lambda pl,f: big(pl,f)=='inside function bodies' and group(f))
table('Function bodies: class template instantiation started inside a body',lambda pl,f: big(pl,f)=='inside function bodies' and next((('yes' if x.startswith('Parser::inst_tag') else 'no') for x in pl[3] if x.startswith(('Parser::inst_tag','Parser::body_tag'))),None))

table('Outside bodies, whole: class template instances against the rest',lambda pl,f: (lambda b: b!='inside function bodies' and not b.startswith('stack cut') and (('class template instance for a declaration: '+ON[pl[2]]) if out(pl,f) and pl[2] is not None else 'the declaration itself' if out(pl,f) else b))(big(pl,f)))
