#!/usr/bin/env python3
# resolve_base.py: settles the 23 conflicts that merge3.sh leaves in work/baseline for 0.6.1. All of them come from 0.6.1's `#if FTLC_CUDA` code
# standing next to our lines; the normal compiler (FTLC_CUDA=0) gets ours, ftlc-cuda keeps the release's text. check_plain.sh compares the result with a merge of the stripped trees.
import os,re
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/baseline/src/'
B=re.compile(r"<<<<<<< 0\.6\.1\n(.*?)\|\|\|\|\|\|\| 0\.5\.11\n(.*?)=======\n(.*?)>>>>>>> ours\n",re.S)
both=lambda u,b,o:u+o
first=lambda u,b,o:o+u
ours=lambda u,b,o:o
def els(u,b,o):  # the release's #else branch is the old text: put ours there
    i=u.index('#else\n')+6; j=u.rindex('#endif\n') if u.endswith('#endif\n') else len(u); return u[:i]+o+u[j:]
R={'front/parser.h':[both],'front/lexer.h':[both],'front/parser.cpp':[lambda u,b,o:u+o],
 'front/parser_state.cpp':[both],
 'front/parser_impl.h':[both,lambda u,b,o:o+'#endif\n',first,both],
 'front/sema_overload.cpp':[ours,ours,lambda u,b,o:u[:u.index('#else\n')+6]+o],
 'front/parse_exprs.cpp':[els],'front/parse_decls.cpp':[els],
 'front/sema_templates.cpp':[lambda u,b,o:u+'#if !FTLC_CUDA\n'+o+'#endif\n',els,first,
   lambda u,b,o:'#endif\n#if FTLC_CUDA\n'+b+'#else\n'+o+'#endif\n',
   lambda u,b,o:'#if !FTLC_CUDA\n'+o+u[u.index('#endif\n'):]],
 'front/sema_funcptr.cpp':[both,lambda u,b,o:u[:u.index('#else\n')]+'        };\n#endif\n'+o],
 'driver/main.cpp':[both,both],'front/preprocess.cpp':[first]}
for f,rules in R.items():
    s=open(E+f).read(); it=iter(rules); s,n=B.subn(lambda m:next(it)(m[1],m[2],m[3]),s)
    assert n==len(rules) and '<<<<<<<' not in s,(f,n); open(E+f,'w').write(s); print(f,n)
