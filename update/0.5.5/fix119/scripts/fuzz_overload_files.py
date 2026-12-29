# fuzz_overload_files.py <n> <seed> <folder> "<name> <compiler> [SWITCH=1 ...]"...: valid programs of 2-4 files and 1-2 headers in which one name (operator==, operator+ or
# a function) is overloaded in headers and in the files: free functions, hidden friends, templates, using-declarations of a namespace's overloads, `namespace n {}`; file-local
# templates, static overloads, friends and using-declarations before or after the #include; macro differences between the files; file order varied.
# Every overload returns its own number and every file calls what it sees; g++ -pedantic-errors decides what is valid and what must be printed.
# NOC=1: never a C file. The first compiler is the reference for "worse than": programs that it gets right and a later one gets wrong are listed.
import sys,random,subprocess,os,tempfile,shutil,concurrent.futures as cf
N,seed,D=int(sys.argv[1]),int(sys.argv[2]),os.path.abspath(sys.argv[3]); CC=[a.split() for a in sys.argv[4:]]
def gen(r):
    op=r.choice(['==','==','==','+','eq']); f='eq' if op=='eq' else 'operator'+op
    call=lambda t:f'eq({t}, {t})' if op=='eq' else f'({t} {op} {t})'
    code=iter(range(1,999)); F={}; H=[]; defs=[]
    body=lambda:f'{{ return {next(code)}; }}'
    nh=r.choice([1,1,1,2]); own=[]
    for h in range(nh):
        t=[]; calls=[]
        def item(kind,k):
            S=f'S{h}{k}'
            if kind=='free': t.append(f'struct {S} {{}};'); t.append(f'inline int {f}({S}, {S}) {body()}'); calls.append(call(S+'()'))
            elif kind=='two': t.append(f'struct {S} {{}}; struct {S}b {{}};\ninline int {f}({S}, {S}) {body()}\ninline int {f}({S}b, {S}b) {body()}'); calls.extend([call(S+'()'),call(S+'b()')])
            elif kind=='decl': t.append(f'struct {S} {{}};\nint {f}({S}, {S});'); defs.append((h,f'int {f}({S}, {S}) {body()}')); calls.append(call(S+'()'))
            elif kind=='friend': t.append(f'struct {S} {{ friend int {f}({S}, {S}) {body()} }};'); calls.append(call(S+'()'))
            elif kind=='tmpl': t.append(f'template <class T> struct {S} {{ T t; }};\ntemplate <class T> int {f}({S}<T>, {S}<T>) {body()}'); calls.append(call(S+'<int>()'))
            elif kind=='deep':  # a template whose result needs an overload declared before it
                if any(c.startswith(('(S','eq(S')) and '<' not in c for c in calls):
                    in_=r.choice([c for c in calls if '<' not in c]); X=in_[1:].split('()')[0] if op!='eq' else in_[3:].split('()')[0]
                    e=f'eq(a.t, b.t)' if op=='eq' else f'a.t {op} b.t'
                    t.append(f'template <class T> struct {S} {{ T t; }};\ntemplate <class T> auto {f}(const {S}<T> &a, const {S}<T> &b) -> decltype({e}) {{ return {next(code)} + ({e}); }}'); calls.append(call(f'{S}<{X}>()'))
            elif kind=='using':
                t.append(f'namespace q{h}{k} {{ struct T {{}}; inline int {f}(T, T) {body()} }}\nusing q{h}{k}::{f};'); calls.append(call(f'q{h}{k}::T()'))
            elif kind=='usingt':
                t.append(f'namespace q{h}{k} {{ template <class U> struct T {{}}; template <class U> int {f}(T<U>, T<U>) {body()} }}\nusing q{h}{k}::{f};'); calls.append(call(f'q{h}{k}::T<int>()'))
            elif kind=='inns': t.append(f'namespace m{h}{k} {{ struct T {{}}; inline int {f}(T, T) {body()} }}'); calls.append(call(f'm{h}{k}::T()'))
            elif kind=='static': t.append(f'struct {S} {{}};\nstatic inline int {f}({S}, {S}) {body()}'); calls.append(call(S+'()'))
            elif kind=='statics':  # an overload set of static functions, as in qdrawhelper_p.h; one calls another
                t.append(f'struct {S} {{}}; struct {S}b {{}};\nstatic inline int {f}({S}, {S}) {body()}'); calls.append(call(S+'()'))
                if op=='eq': t.append(f'static inline int eq({S}, {S}, int) {{ return {next(code)} + eq({S}(), {S}()); }}'); calls.append(f'eq({S}(), {S}(), 0)')
                t.append(f'static inline int {f}({S}b, {S}b) {{ return {next(code)} + {call(S+"()")}; }}'); calls.append(call(S+'b()'))
            elif kind=='empty': t.append('namespace n {}')
            elif kind=='mac': t.append(f'#ifdef FOO\nstruct {S} {{}};\n#endif')
        ks=['free','free','friend','friend','two','decl','tmpl','deep','using','usingt','inns','static','statics','statics','empty','empty']
        n=r.randint(1,5); seq=[r.choice(ks) for _ in range(n)]
        if not any(x in seq for x in('free','two','decl')): seq.insert(r.randint(0,len(seq)),r.choice(['free','decl']))
        for k,x in enumerate(seq): item(x,k)
        pre=[]
        if r.random()<.7: pre.append(r.choice(['#ifdef FOO\n#endif','#ifdef FOO\nenum { foo%d = 1 };\n#endif'%h]))
        if h and r.random()<.5: pre.append('#include "h0.h"'); own.append({0,1})
        else: own.append({h})
        txt='\n'.join(pre+t)+'\n'
        F[f'h{h}.h']=txt if r.random()<.1 else '#pragma once\n'+txt if r.random()<.7 else f'#ifndef H{h}\n#define H{h}\n{txt}#endif\n'
        H.append(calls)
    nf=r.choice([1,2,2,3])  # files besides main.cpp
    names=[f'u{i}' for i in range(nf)]+['main']; where={}
    for d,(h,txt) in enumerate(defs): where.setdefault(r.randint(0,nf),[]).append((h,txt))
    for i,nm in enumerate(names):
        inc=[h for h in range(nh) if r.random()<.8]
        for h,_ in where.get(i,[]):
            if h not in inc: inc.append(h)
        if nm=='main' and not inc: inc=[0]
        r.shuffle(inc); before=[]; after=[]; calls=[]
        for k in range(r.choice([0,1,1,2,3])):
            L=f'L{i}{k}'; kind=r.choice(['tmpl','tmpl','tmpl','static','static','friend','plain','anon','atmpl','using','empty','ltmpl'])
            if kind=='tmpl': x=f'template <class T> struct {L} {{}};\ntemplate <class T> static int {f}({L}<T>, {L}<T>) {body()}'; c=call(L+'<int>()')
            elif kind=='ltmpl': x=f'template <class T> struct {L} {{}};\ntemplate <class T> int {f}({L}<T>, {L}<T>) {body()}'; c=call(L+'<int>()')
            elif kind=='static': x=f'struct {L} {{}};\nstatic int {f}({L}, {L}) {body()}'; c=call(L+'()')
            elif kind=='plain': x=f'struct {L} {{}};\nint {f}({L}, {L}) {body()}'; c=call(L+'()')
            elif kind=='friend': x=f'struct {L} {{ friend int {f}({L}, {L}) {body()} }};'; c=call(L+'()')
            elif kind=='anon': x=f'namespace {{ struct {L} {{}}; int {f}({L}, {L}) {body()} }}'; c=call(L+'()')
            elif kind=='atmpl': x=f'namespace {{ template <class T> struct {L} {{}}; template <class T> int {f}({L}<T>, {L}<T>) {body()} }}'; c=call(L+'<int>()')
            elif kind=='using': x=f'namespace w{i}{k} {{ struct T {{}}; inline int {f}(T, T) {body()} }}\nusing w{i}{k}::{f};'; c=call(f'w{i}{k}::T()')
            else: x='namespace n {}'; c=None
            (before if r.random()<.25 else after).append(x)
            if c and r.random()<.7: calls.append(c)
        seen=set().union(*[own[h] for h in inc]) if inc else set()
        calls+=[c for h in sorted(seen) for c in H[h] if r.random()<.85]; r.shuffle(calls)
        t=('#define FOO\n' if r.random()<.5 else '')+''.join(x+'\n' for x in before)+''.join(f'#include "h{h}.h"\n' for h in inc)+''.join(x+'\n' for x in after)
        dd=''.join(x+'\n' for _,x in where.get(i,[])); late=r.random()<.5
        if not late: t+=dd
        t+='extern "C" int printf(const char *, ...);\n'
        run=''.join(f'  printf("%d ", {c});\n' for c in calls)
        t+=(f'void {nm}() {{\n{run}}}\n' if nm!='main' else ''.join(f'void {x}();\n' for x in names[:-1])+f'int main() {{\n{run}'+''.join(f'  {x}();\n' for x in names[:-1])+'}\n')
        if late: t+=dd
        F[nm+'.cpp']=t
    order=[x+'.cpp' for x in names]
    if r.random()<.3 and not os.environ.get('NOC'): F['c.c']='int c_part(void) { return 0; }\n'; order.append('c.c')  # a C file changes how ftlc reads the headers of the command
    r.shuffle(order)
    return F,order,r.random()<.2
def one(i):
    F,order,sep=gen(random.Random(seed*100003+i)); w=f'{D}/{seed}-{i}'; os.makedirs(w); R=[]
    for n,t in F.items(): open(f'{w}/{n}','w').write(t)
    open(w+'/order','w').write(' '.join(order)+(' (each with -c, then linked)' if sep else '')+'\n')
    for z,c in enumerate([['g++','g++','-pedantic-errors']]+CC):
        opt=[a for a in c[2:] if a[0]=='-']; env={**os.environ,**dict(e.split('=') for e in c[2:] if e[0]!='-'),'FTLC_NOCACHE':'1','FTLC_JOBS':'1'}; x=f'{w}/x{z}'
        def go(a):
            try: return subprocess.run([c[1],'-w',*opt,*a],cwd=w,capture_output=True,text=True,env=env,timeout=20,errors='replace')
            except subprocess.TimeoutExpired: return subprocess.CompletedProcess(a,99,'','error: compiler did not finish in 20 s')
        if sep:
            for s in order:
                p=go(['-c',s,'-o',f'{s}.{z}.o'])
                if p.returncode: break
            else: p=go([f'{s}.{z}.o' for s in order]+['-o',x])
        else: p=go([*order,'-o',x])
        if p.returncode: R.append('ERR '+next((l.split('error: ')[1][:90] for l in p.stderr.split('\n') if 'error: ' in l),f'exit {p.returncode} {p.stderr[:80]}'))
        else:
            q=subprocess.run([x],capture_output=True,text=True,timeout=20); R.append(f'{q.stdout}exit {q.returncode}')
        for n in os.listdir(w):
            if n.endswith('.o') or n==f'x{z}': os.remove(f'{w}/{n}')
        if z==0 and p.returncode: break
    if R[0].startswith('ERR') or all(x==R[0] for x in R): shutil.rmtree(w)
    return f'{seed}-{i}',R
if __name__=='__main__':
    os.makedirs(D)
    size=lambda x:sum(os.path.getsize(f'{D}/{x}/{n}') for n in os.listdir(f'{D}/{x}'))
    with cf.ThreadPoolExecutor(12) as ex: X=list(ex.map(one,range(N)))
    ok=[x for x in X if not x[1][0].startswith('ERR')]; print(f'{len(ok)} valid programs of {N}, seed {seed}')
    if len(ok)<N: 
        from collections import Counter
        print('not valid:',Counter(x[1][0][:50] for x in X if x[1][0].startswith('ERR')).most_common(4))
    for k,c in enumerate(CC,1):
        b=[x for x in ok if x[1][k]!=x[1][0]]; w=[x for x in b if x[1][1]==x[1][0]]
        print(f'{c[0]:12} wrong {len(b)} ({sum(x[1][k].startswith("ERR") for x in b)} rejected); right with {CC[0][0]} but wrong here: {len(w)}')
        for j in range(2,k):
            print(f'{"":12} right with {CC[j-1][0]} but wrong here:',len([x for x in b if x[1][j]==x[1][0]]),*[x[0] for x in b if x[1][j]==x[1][0]][:8])
        for x in (w or b)[:20 if w else 3]: print('    ',x[0],'|',x[1][0],'|',x[1][k][:110])
        if '--kinds' in os.environ.get('FZ',''):
            import re,collections
            g=collections.defaultdict(list)
            for x in b: g[re.sub(r"'[^']*'|\d+",'_',x[1][k])[:60]].append(x[0])
            for m,v in sorted(g.items(),key=lambda z:-len(z[1])): print('     kind',len(v),m,sorted(v,key=size)[:4])
