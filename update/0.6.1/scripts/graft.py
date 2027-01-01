#!/usr/bin/env python3
# graft.py <full tree> <its stripped copy> <stripped tree with changes> <out tree>: puts the changes made in the stripped tree (strip_cuda.py) into the full tree.
# A change whose lines stand together in the full file is made there. One that reaches across a CUDA directive becomes
# `#if FTLC_CUDA <release's text> #else <ours> #endif`. check_plain.sh proves the result: stripping OUT must give the stripped tree with changes.
import difflib,os,re,shutil,sys
full,plain,new,out=sys.argv[1:5]; shutil.rmtree(out,ignore_errors=True); shutil.copytree(full,out)
rd=lambda p:open(p,encoding='utf8',errors='surrogateescape').read().splitlines(True)
def keep(lines):  # index of every line the normal compiler sees, and the directive depth before every line
    ix=[];st=[];dep=[]
    for i,l in enumerate(lines):
        m=re.match(r'\s*#\s*(ifdef|ifndef|if|else|elif|endif)\b\s*(.*)',l); on=all(x is not False for x in st); dep.append(len(st))
        if m:
            k,c=m[1],re.sub(r'\s*//.*','',m[2]).strip()
            if k.startswith('if'):
                v={'FTLC_CUDA':False,'!FTLC_CUDA':True}.get(c) if k=='if' else None; st.append(v)
                if v is None and on: ix.append(i)
                continue
            if k=='else' and st[-1] is not None: st[-1]=not st[-1]; continue
            if k=='endif':
                v=st.pop()
                if v is not None: continue
                on=all(x is not False for x in st)
        if on: ix.append(i)
    dep.append(0); return ix,dep
def balanced(lines):
    d=0
    for l in lines:
        m=re.match(r'\s*#\s*(ifdef|ifndef|if|else|elif|endif)\b',l)
        if not m: continue
        if m[1].startswith('if'): d+=1
        elif m[1]=='endif':
            d-=1
            if d<0: return False
        elif d==0: return False
    return d==0
wrapped=0
for d,_,fs in os.walk(new):
    for f in fs:
        r=os.path.relpath(os.path.join(d,f),new); p=os.path.join(plain,r); o=os.path.join(out,r)
        if not os.path.exists(p): os.makedirs(os.path.dirname(o),exist_ok=True); shutil.copy(os.path.join(new,r),o); print('new file',r); continue
        if open(p,'rb').read()==open(os.path.join(new,r),'rb').read(): continue
        F,P,N=rd(os.path.join(full,r)),rd(p),rd(os.path.join(new,r)); ix,_=keep(F); assert [F[i] for i in ix]==P,r
        ops=[list(x[1:]) for x in difflib.SequenceMatcher(None,P,N,False).get_opcodes() if x[0]!='equal']
        edits=[]
        for a,b,c,e in ops:
            A=ix[a] if a<len(ix) else len(F); B=ix[b-1]+1 if b>a else A
            if b==a and a>0: A=B=ix[a-1]+1  # an insertion follows the line before it
            if b-a==B-A: edits.append([A,B,a,b,N[c:e],False]); continue
            # reaches across a directive: grow over whole lines until the directives inside are balanced
            x,y=a,b
            while not balanced(F[A:B]):
                best=None
                for X,Y in((x-1,y),(x,y+1),(x-1,y+1)): 
                    if X>=0 and Y<=len(ix) and balanced(F[ix[X]:ix[Y-1]+1]): best=(X,Y); break
                x,y=best or (max(0,x-1),min(len(ix),y+1)); A,B=ix[x],ix[y-1]+1
                assert y-x<400,(r,a)
            edits.append([A,B,x,y,P[x:a]+N[c:e]+P[b:y],True])
        for g,h in zip(edits,edits[1:]): assert g[1]<=h[0],(r,'overlap',g[:4],h[:4])
        for A,B,x,y,t,w in reversed(edits):
            if w: wrapped+=1; print('across a directive:',r,A+1,B); t=['#if FTLC_CUDA\n']+F[A:B]+['#else\n']+t+['#endif\n']
            F[A:B]=t
        open(o,'w',encoding='utf8',errors='surrogateescape').write(''.join(F)); print(r,len(edits))
print('wrapped',wrapped)
