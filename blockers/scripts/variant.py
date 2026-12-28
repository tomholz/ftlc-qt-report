# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# variant.py <tag> -A 125,152 | +183,119 [compiler]: build 0.4.28 with all groups except the named ones (-), or with only the named ones (+)
import sys,os,shutil,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hunks import regions; from groups import BASE,G
Q=os.environ['QT_ROOT']+'/'; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag,sel=sys.argv[1:3]; names=[x for x in sel[1:].split(',') if x]
edits=[x for x in names if x in ('216','139')]; names=[x for x in names if x not in edits]  # parts of group fp, switched off by small edits (only with -)
for n in names: assert n in G,n
on=[g for g in G if (g in names)==(sel[0]=='+')]
if os.environ.get('NOBASE'): N={'125':[34],'122':[28,126],'121':[32,116],'184':[30,113],'169':[50],'214':[37],'185':[40,56]}; BASE=sorted({i for g in on for i in N.get(g,[])})  # only the helpers these groups call
keep=set(BASE)|{i for g in on for i in G[g]}
if '125' in on: keep.add(58)
a,b=Q+'scratch/src28-clean/src',Q+'scratch/ftlcfix28/src'; d=f'{H}/work/v/{tag}'
os.makedirs(d,exist_ok=True)
if not os.path.exists(d+'/src'): shutil.copytree(a,d+'/src'); os.makedirs(d+'/build',exist_ok=True); shutil.copytree(Q+'scratch/ftlcfix28/build/gen',d+'/build/gen')
by={}
for r in regions(a,b): by.setdefault(r[1],[]).append(r)
for p,rs in by.items():
    L=open(f'{a}/{p}','rb').read().decode('latin1').splitlines(True); o=[];at=0
    for n,_,i,j,k,l,old,new in rs:
        o+=L[at:i]; o+=new if n in keep else old; at=j
    open(f'{d}/src/{p}','wb').write(''.join(o+L[at:]).encode('latin1'))
def edit(p,old,new):
    t=open(f'{d}/src/{p}',encoding='latin1').read(); assert t.count(old)==1,(p,old,t.count(old)); open(f'{d}/src/{p}','w',encoding='latin1').write(t.replace(old,new))
if '125' in on and '152' not in on: edit('front/sema_funcptr.cpp','        if (!f->runtime) f->referenced = true;\n','')
if '216' in edits:
    edit('front/sema_funcptr.cpp','return t->kind == TypeKind::Ref && !t->copy_in; }','return false; }')
    edit('front/sema_arith_ext.cpp','&& e->kind == ExprKind::FuncRef && e->fn && !(e->fn->cls && !e->fn->is_static)','&& false && e->kind == ExprKind::FuncRef && e->fn && !(e->fn->cls && !e->fn->is_static)')
if '139' in edits:
    edit('front/sema_funcptr.cpp','bool keep = !info.wrapper && via_base.empty();','bool keep = false;')
    edit('front/sema_funcptr.cpp','if (arm.cs && arm.ty == f->ty','if (false && arm.cs && arm.ty == f->ty')
    edit('front/parser.cpp','Override defer(defer_dispatchers_, !cxx()','Override defer(defer_dispatchers_, false && !cxx()')
r=subprocess.run([Q+'ftlc-0.4.28/ftlc','-std=c++23','-O3','-w','-Isrc','-Ibuild/gen','src/unity.cpp','-static','-o','build/ftlc.'+tag],cwd=d,env={**os.environ,'FTLC_NOCACHE':'1'},capture_output=True,text=True)
print(tag,'rc',r.returncode,'on:',' '.join(on)); print(r.stderr[:1500])
