# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# diagnostics.py: an error in a function that nothing calls: who reports it? Two files on one command line (delayed bodies act only then).
import subprocess,os,sys
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); W=P+'/work/diag'; os.makedirs(W,exist_ok=True)
pre='struct Q { int pub; private: int priv; }; int two(int, int); struct N; const int k = 1;\n'
ctx={'free function':'int f(int x) { %s return x; }','static function':'static int f(int x) { %s return x; }','inline function':'inline int f(int x) { %s return x; }',
'member defined outside its class':'struct A { int f(int x); int a; }; int A::f(int x) { %s return x; }','member defined inside its class':'struct A { int a; int f(int x) { %s return x; } };',
'function template':'template <class T> int f(T x) { %s return x; }'}
err={'unbalanced (':'two(x, 1;','missing ;':'int y = 1 x = y;','undeclared name':'x = undeclared_name;','unknown type':'Unknown_type u;','too few arguments':'two(x);','no such member':'Q q; q.nope = 1;',
'private member':'Q q; q.priv = 1;','assignment to const':'k = x;','int = string':'x = "text";','static_assert(false)':'static_assert(sizeof(int) == 3);','duplicate local':'int z; int z;','goto without label':'goto nowhere;'}
F=P+'/work/cc/c-all/build/ftlc'; V={'g++':(['g++','-std=c++20','-w','-fsyntax-only'],{}),'ftlc':([F,'-std=c++20','-w'],{}),'delayed':([P+'/work/cc/o-CHECK/build/ftlc','-std=c++20','-w'],{'FTLC_LAZYALL':'3','FTLC_LAZYCHECK':'1'})}
open(W+'/m.cpp','w').write('int main() { return 0; }\n')
tot={v:0 for v in V}
print('| error \\ in a |',' | '.join(ctx),'|');print('|---'*(len(ctx)+1)+'|')
for e,s in err.items():
    row=[]
    for c,t in ctx.items():
        open(W+'/a.cpp','w').write(pre+t%s+'\n'); r=[]
        for v,(cmd,env) in V.items():
            o=[] if v=='g++' else ['-o',W+'/out']
            bad=subprocess.run(cmd+['a.cpp','m.cpp']+o,cwd=W,env={**os.environ,'FTLC_NOCACHE':'1',**env},capture_output=True).returncode!=0
            r.append('yes' if bad else 'no'); tot[v]+=bad
        row.append(' / '.join(r))
    print('|',e,'|',' | '.join(row),'|')
print('Each cell: reported by g++ / by ftlc / by ftlc with delayed bodies and the token check (FTLC_LAZYALL=3 FTLC_LAZYCHECK=1).',tot,'of',len(ctx)*len(err))
