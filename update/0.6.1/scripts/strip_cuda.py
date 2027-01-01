#!/usr/bin/env python3
# strip_cuda.py <src in> <src out>: copies a source tree with every `#if FTLC_CUDA` / `#if !FTLC_CUDA` region settled as in the normal compiler (FTLC_CUDA=0). Used only for reading differences.
import os,re,shutil,sys
a,b=sys.argv[1:3]; shutil.rmtree(b,ignore_errors=True); left=set()
for d,_,fs in os.walk(a):
    if '/cuda' in d[len(a):]: continue
    for f in fs:
        p=os.path.join(d,f); o=os.path.join(b,os.path.relpath(p,a)); os.makedirs(os.path.dirname(o),exist_ok=True)
        raw=open(p,'rb').read()
        if b'FTLC_CUDA' not in raw or not f.endswith(('.cpp','.h','.hpp','.inc','.c')): open(o,'wb').write(raw); continue
        out=[]; st=[]  # stack: None (other condition) or current truth
        for l in raw.decode('utf8','surrogateescape').splitlines(True):
            s=l.strip(); m=re.match(r'#\s*(if|ifdef|ifndef|else|elif|endif)\b\s*(.*)',s); on=all(x is not False for x in st)
            if m:
                k,c=m[1],re.sub(r'\s*//.*','',m[2]).strip()
                if k.startswith('if'):
                    v={'FTLC_CUDA':False,'!FTLC_CUDA':True}.get(c) if k=='if' else None
                    st.append(v)
                    if v is None and on: out.append(l)
                    if 'FTLC_CUDA' in c and v is None: left.add(f'{p}: {s}')
                    continue
                if k=='else' and st[-1] is not None: st[-1]=not st[-1]; continue
                if k=='elif' and st[-1] is not None: left.add(f'{p}: elif {s}')
                if k=='endif':
                    v=st.pop()
                    if v is not None: continue
                    on=all(x is not False for x in st)
            if on: out.append(l)
        assert not st,p
        open(o,'wb').write(''.join(out).encode('utf8','surrogateescape'))
for x in sorted(left): print('not settled:',x)
