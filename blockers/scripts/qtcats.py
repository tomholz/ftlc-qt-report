# qtcats.py: sizes of the Qt changes per category, from raw/qtbase-working-tree.patch
import re,sys,collections,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,H+'/scripts'); from units import U
CAT={
 'one program: a class or macro must be the same in every file':['removed_api-core','removed_api-gui+widgets','socketnotifier','logging','qmetaobject','qobject','mimetypes','qfontdatabase'],
 'renamed or named things that clash between files (ftlc bugs)':['hb-named-structs','hb-B0','qhash.cpp','qpainterpath','qmessagebox'],
}
of={u:c for c,l in CAT.items() for u in l}; t=open(H+'/raw/qtbase-working-tree.patch').read(); S=collections.defaultdict(lambda:[0,0,0])
X={'src/3rdparty/pcre2/src/config.h':'ftlc limit: JIT code','src/corelib/global/qnumeric_p.h':'ftlc limit: instruction or intrinsic missing','src/corelib/global/qfloat16.cpp':'ftlc limit: instruction or intrinsic missing','src/plugins/tls/openssl/CMakeLists.txt':'one program: a class or macro must be the same in every file','cmake/modulecppexports.h.in':'one program: a class or macro must be the same in every file','src/corelib/global/q20chrono.h':'library identity macros','src/corelib/global/qcompare.h':'library identity macros'}
for f in re.split(r'(?m)^(?=diff )',t):
    m=re.search(r'\+\+\+ b/(\S+)',f)
    if not m: continue
    p=m[1]; u=next((u for u,l in U.items() if any(p==q or q[-1]=='/' and p.startswith(q) for q in l)),None)
    c=X.get(p) or ('one program: a class or macro must be the same in every file' if 'removed_api' in p else of.get(u,'ftlc bug: other source changes'))
    s=S[c]; s[0]+=1; s[1]+=len(re.findall(r'(?m)^\+(?!\+\+ )',f)); s[2]+=len(re.findall(r'(?m)^-(?!-- )',f))
for c,s in sorted(S.items(),key=lambda x:-x[1][0]): print(f'{s[0]:4} files +{s[1]} -{s[2]}  {c}')
print(sum(s[0] for s in S.values()),sum(s[1] for s in S.values()),sum(s[2] for s in S.values()))
