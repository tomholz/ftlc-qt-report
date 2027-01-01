# fuzz_static.py <n> <seed> "<name> <compiler> [SWITCH=1 ...]"...: valid programs of 2-4 files and 3-7 headers in which wrong reuse of a header shows in the output.
# Headers hold per-file state (static variables, unnamed namespaces), static functions that use it (their own or that of a header they include), static functions declared
# before they are defined, #ifndef defaults, option macros, includes inside cycles, parts without a guard. Only internal functions touch per-file state, so g++ is a valid reference.
import sys,random,subprocess,os,tempfile,concurrent.futures as cf
N,seed=int(sys.argv[1]),int(sys.argv[2]); CC=[a.split() for a in sys.argv[3:]]; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def gen(r):
    k=r.randint(3,7); F={}; inc={}; state=[]; pure={}
    for i in range(k):
        sub=[j for j in range(i) if r.random()<.45]; r.shuffle(sub); inc[i]=sub
        cyc=[j for j in range(i+1,k) if r.random()<.08]
        kind=r.choice(['plain','var','anon','calm','fwd','use','use','konst','macro','part','inline']); state.append(kind)
        t=''.join(f'#include "h{j}.h"\n' for j in sub)
        deps=set(); st=list(sub)
        while st:
            x=st.pop()
            if x not in deps: deps.add(x); st+=inc[x]
        used=[j for j in sorted(deps) if r.random()<.6]
        if kind=='konst': used=[j for j in used if pure[j]]  # g++ runs such an initialiser once per file, ftlc once: only values may differ, not side effects
        pure[i]=kind in('fwd','use','macro','konst','calm') and all(pure[j] for j in used)
        call=''.join(f' + s{j}()' for j in used)
        if kind=='var': t+=f'static int v{i};\nstatic int s{i}() {{ return ++v{i}{call}; }}\n'
        elif kind=='anon': t+=f'namespace {{ int v{i}; int s{i}() {{ v{i} += 2; return v{i}{call}; }} }}\n'
        elif kind=='calm': t+='namespace N { '*(i%2)+f'namespace {{ struct A{i}; struct A{i} {{ static int g() {{ return {i}; }} int a; }}; const int k{i} = {i+2}; '+r.choice(['',f'static int l{i};',f'inline int q{i}() {{ static int z; return ++z; }}',f'template <class T, class U = int> T t{i}(T v) {{ return v; }}','template <class T> int e(T) { static int z; return ++z; } '])+f' int s{i}() {{ {r.choice(["","","static int z; ++z;"])} return k{i} + A{i}::g(){call}; }} }}\n'+(f'}} using N::s{i};\n' if i%2 else '')
        elif kind=='fwd': t+=f'static int s{i}();\nstatic int s{i}() {{ return {i+1}{call}; }}\n'
        elif kind=='konst': t+=f'{r.choice(["static ",""])}const int k{i} = {i+2}{call};\nstatic int s{i}() {{ return k{i}; }}\n'
        elif kind=='use': t+=f'static int s{i}() {{ return {i+1}{call}; }}\n'
        elif kind=='macro': t+=f'#ifndef M{r.randint(0,2)}\n#define M{r.randint(0,2)} {i+3}\n#endif\n#ifdef OPT\nstatic int s{i}() {{ return 100{call}; }}\n#else\nstatic int s{i}() {{ return 7{call}; }}\n#endif\n'
        elif kind=='part': F[f'p{i}.inc']=r.choice([f'namespace {{ int s{i}() {{ return {i}{call}; }} }}\n',f'static int v{i};\nstatic int s{i}() {{ return v{i} += 3{call and " + 0"}; }}\n',f'static int s{i}() {{ return {i}{call}; }}\n']); t+=f'#include "p{i}.inc"\n'
        else: t+=f'inline int c{i}() {{ static int z; return ++z; }}\nstatic int s{i}() {{ return c{i}(){call}; }}\n'
        t+=''.join(f'#include "h{j}.h"\n' for j in cyc)
        g=r.choice(['plain','if0','once'])
        F[f'h{i}.h']='#pragma once\n'+t if g=='once' else ('#if 0\n#endif\n' if g=='if0' else '')+f'#ifndef H{i}\n#define H{i}\n{t}#endif\n'
    # a cycle can put a use before its declaration; such programs are rejected by g++ and skipped
    u=r.randint(2,4)
    for q in range(u):
        top=r.sample(range(k),r.randint(1,min(4,k))); seen=set(); st=list(top)
        while st:
            x=st.pop()
            if x not in seen: seen.add(x); st+=inc[x]
        t=('#define OPT\n' if r.random()<.3 else '')+(f'#define M{r.randint(0,2)} {q+50}\n' if r.random()<.3 else '')+''.join(f'#include "h{j}.h"\n' for j in top)
        t+=f'int f{q}() {{ int n = 0;\n'+''.join(f'n = n * 3 + s{j}();\n' for j in sorted(seen))+''.join(f'#ifdef M{m}\nn = n * 5 + M{m};\n#endif\n' for m in range(3))+'return n; }\n'
        if q==u-1: t+='#include <stdio.h>\n'+''.join(f'int f{z}();\n' for z in range(q))+'int main() { for (int k = 0; k < 2; ++k) {'+''.join(f' printf("%d ", f{z}());' for z in range(u))+' } }\n'
        F[f'u{q}.cpp']=t
    return F
def one(i):
    F=gen(random.Random(seed*100003+i)); w=tempfile.mkdtemp(dir=H+'/work/fs'); src=sorted(x for x in F if x.endswith('.cpp')); R=[]
    for n,t in F.items(): open(f'{w}/{n}','w').write(t)
    for c in [['g++','g++']]+CC:
        p=subprocess.run([c[1],'-w','-std=c++23',*src,'-o','x'],cwd=w,capture_output=True,text=True,env={**os.environ,**dict(e.split('=') for e in c[2:]),'FTLC_NOCACHE':'1','FTLC_JOBS':'1'})
        R.append('ERR '+next((l.split('error: ')[1][:60] for l in p.stderr.split('\n') if 'error: ' in l),'?') if p.returncode else subprocess.run(['./x'],cwd=w,capture_output=True,text=True).stdout)
    return w,R
os.makedirs(H+'/work/fs',exist_ok=True)
with cf.ThreadPoolExecutor(8) as ex: X=list(ex.map(one,range(N)))
ok=[x for x in X if not x[1][0].startswith('ERR')]; print(f'{len(ok)} valid programs of {N}, seed {seed}')
for k,c in enumerate(CC,1):
    b=[x for x in ok if x[1][k]!=x[1][0]]; print(f'{c[0]:12} wrong {len(b)} ({sum(x[1][k].startswith("ERR") for x in b)} rejected)',[(os.path.basename(x[0]),x[1][0],x[1][k][:60]) for x in b[:3]] if b else '')
    if os.environ.get('KINDS'):
        import re,collections
        print('    ',collections.Counter(re.sub(r"'[^']*'","_",x[1][k][:60]) if x[1][k].startswith('ERR') else 'wrong output' for x in b).most_common(6))
