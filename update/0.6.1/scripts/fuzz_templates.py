# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# fuzz_templates.py <n> <seed> <compiler>...: valid programs of 2-3 files and 3-6 headers; every file calls the function templates of the
# headers it includes. Counts programs that a compiler rejects or that print something else than with g++.
import sys,random,subprocess,os,tempfile,collections,concurrent.futures as cf
N,seed=int(sys.argv[1]),int(sys.argv[2]); CC=[os.path.abspath(x) for x in sys.argv[3:]]; H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def gen(r):
    k=r.randint(3,6); F={}; inc={}; body={}
    for i in range(k):
        sub=[j for j in range(i) if r.random()<.45]; r.shuffle(sub); inc[i]=sub
        g=r.choice(['plain','if0','if0','once']); var=r.random()<.3
        t=''.join(f'#include "h{j}.h"\n' for j in sub)+f'struct S{i} {{ int a = {i+1}; }};\ntemplate <class T> int m{i}(const S{i}& x, const T&) {{ return x.a * 10 + sizeof(T); }}\n'
        t+=f'template <class T> int shared(const S{i}& x, const T&) {{ return x.a * 100; }}\n'
        if var: t+=f'#ifdef OPT\ntemplate <class T> int opt{i}(T) {{ return 1; }}\n#endif\n'
        F[f'h{i}.h']='#pragma once\n'+t if g=='once' else ('#if 0\n#endif\n' if g=='if0' else '')+f'#ifndef H{i}\n#define H{i}\n{t}#endif\n'
    u=r.randint(2,3)
    for q in range(u):
        top=r.sample(range(k),r.randint(1,min(3,k))); seen=set(); st=list(top)
        while st:
            x=st.pop()
            if x not in seen: seen.add(x); st+=inc[x]
        t=('#define OPT\n' if r.random()<.3 else '')+''.join(f'#include "h{j}.h"\n' for j in top)
        call=' + '.join([f'm{j}(S{j}(), {r.choice(["1","2L","short(3)"])}) + shared(S{j}(), 1)' for j in sorted(seen)])
        t+=f'int f{q}() {{ return {call}; }}\n'
        if q==u-1: t+='#include <stdio.h>\n'+''.join(f'int f{z}();\n' for z in range(q))+'int main() { printf("'+'%d '*u+'\\n", '+', '.join(f'f{z}()' for z in range(u))+'); }\n'
        F[f'u{q}.cpp']=t
    return F
def one(i):
    F=gen(random.Random(seed*100003+i)); w=tempfile.mkdtemp(dir=H+'/work/fz'); src=sorted(x for x in F if x.endswith('.cpp')); R=[]
    for n,t in F.items(): open(f'{w}/{n}','w').write(t)
    for c in ['g++']+CC:
        p=subprocess.run([c,'-w','-std=c++23',*src,'-o','x'],cwd=w,capture_output=True,text=True,env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'1'})
        R.append('ERR '+next((l.split('error: ')[1][:40] for l in p.stderr.split('\n') if 'error: ' in l),'?') if p.returncode else subprocess.run(['./x'],cwd=w,capture_output=True,text=True).stdout)
    return w,R
os.makedirs(H+'/work/fz',exist_ok=True)
with cf.ThreadPoolExecutor(8) as ex: X=list(ex.map(one,range(N)))
ok=[x for x in X if not x[1][0].startswith('ERR')]; print(f'{len(ok)} valid programs of {N}, seed {seed}')
for k,c in enumerate(CC,1):
    b=[x for x in ok if x[1][k]!=x[1][0]]; print(f'{os.path.basename(c):22} wrong {len(b)} ({sum(x[1][k].startswith("ERR") for x in b)} rejected)',os.path.relpath(b[0][0],H) if b else '',b[0][1][k][:60] if b else '')
