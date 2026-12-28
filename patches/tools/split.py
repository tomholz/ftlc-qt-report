"""split.py <base tree> <full tree> <out tree> <TAG,TAG,...>
Writes <base tree> plus only those changes of <full tree> that belong to the given tags.
Every group of changed lines has a tag (table T below). Groups that mix several ideas are annotated with //@if lines (E and MIX).
With all tags the result is <full tree>, with none it is <base tree>: `check` verifies both."""
import sys,os,shutil,re
sys.path.insert(0,os.path.dirname(__file__))
from groups import groups
from tags import T,E,MIX,ALL
def cond(e,on): return bool(eval(re.sub(r'\w+',lambda m:m[0] if m[0] in('and','or','not') else str(m[0] in on),e)))
def annotated(text,on):
    out=[];st=[]
    for l in text.split('\n'):
        s=l.strip()
        if s.startswith('//@if '): st.append(cond(s[6:],on)); assert all(w in ALL or w in('and','or','not') for w in re.findall(r'\w+',s[6:])),s
        elif s=='//@else': st[-1]=not st[-1]
        elif s=='//@end': st.pop()
        elif all(st): out.append(l)
    assert not st
    return out
def build(base,full,on):
    res={}
    seen=set()
    for d,_,fs in sorted(os.walk(full)):
        for f in sorted(fs):
            if f.endswith(('.orig','.rej')): continue
            p=os.path.relpath(os.path.join(d,f),full)
            gs,A=groups(os.path.join(base,p),os.path.join(full,p))
            if not gs: continue
            out=[];at=0
            for k,(s,old,new) in enumerate(gs):
                key=f'{p}:{k}'; seen.add(key)
                out+=A[at:s]; at=s+len(old)
                if key in MIX: out+=annotated(MIX[key].strip('\n'),on) if annotated(MIX[key].strip('\n'),on)!=[''] else []
                elif key in E:
                    c,subs=E[key]
                    if cond(c,on):
                        t='\n'.join(new)
                        for a,b in subs:
                            a=a.strip('\n');b=b.strip('\n')
                            assert t.count(a)==1,(key,t.count(a),a)
                            t=t.replace(a,b)
                        out+=annotated(t,on)
                    else: out+=old
                else: out+=new if cond(T.get(key) or T[p],on) else old
            out+=A[at:]
            res[p]='\n'.join(out)
    for k in list(E)+list(MIX): assert k in seen,k
    return res
def write(base,full,out,on):
    if not os.path.exists(out): shutil.copytree(base,out)
    for p,t in build(base,full,on).items():
        q=os.path.join(out,p)
        if open(q,errors='surrogateescape').read()!=t: open(q,'w',errors='surrogateescape').write(t)
if __name__=='__main__':
    b,f=sys.argv[1:3]
    if sys.argv[3]=='check':
        for on,ref in ((set(ALL),f),(set(),b)):
            for p,t in build(b,f,on).items():
                r=open(os.path.join(ref,p),errors='surrogateescape').read()
                if r!=t:
                    import difflib
                    print('DIFFERS',p,'all' if on else 'none');print('\n'.join(list(difflib.unified_diff(r.split('\n'),t.split('\n'),lineterm='',n=0))[:30]))
        print('checked')
    else:
        on=set(sys.argv[4].split(',')) if sys.argv[4] else set(); assert on<=set(ALL),on-set(ALL)
        write(b,f,sys.argv[3],on)
