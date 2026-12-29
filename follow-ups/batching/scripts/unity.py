# unity.py <group size> <out dir> <sources in> <sources out> [regex alone]: candidate (a): real unity files (#include of N sources), leaving out what Qt marks NO_UNITY_BUILD(_SOURCES)
import glob,os,re,sys
n,D,src,out=int(sys.argv[1]),*sys.argv[2:5]; alone=re.compile(sys.argv[5]) if len(sys.argv)>5 else None; os.makedirs(D,exist_ok=True)
QT='<qt>/qtbase/src/'; no=set(); whole=set()
for f in glob.glob(QT+'**/CMakeLists.txt',recursive=True):
    t=open(f).read(); d=os.path.dirname(f)[len(QT):]
    for m in re.finditer(r'NO_UNITY_BUILD_SOURCES\s+(.*?)(?=\n\s*[A-Z_]{4,}\b|\))',t,re.S): no|={os.path.normpath(os.path.join(d,x)) for x in re.sub(r'#.*','',m[1]).split()}
    for m in re.finditer(r'qt_internal_add_\w+\((\w+)[^()]*?\n\s+NO_UNITY_BUILD\s*\n',t): whole.add(d)
rel=lambda f: re.sub(r'^.*?/qtbase/src/','',f)
S=[l for l in open(src).read().split('\n') if l]; O=[]; G={}; skipped=0
for f in S:
    r=rel(f)
    if r==f or r in no or any(r.startswith(w+'/') for w in whole) or (alone and alone.search(f)) or '3rdparty' in r: skipped+=1; O.append(f); continue
    k=r.split('/')[0]; G.setdefault(k,[]).append(f)
for k,v in G.items():
    for i in range(0,len(v),n):
        u=f'{D}/unity_{k}_{i//n}_{n}.cpp'; open(u,'w').write(''.join(f'#include "{f}"\n' for f in v[i:i+n])); O.append(u)
open(out,'w').write('\n'.join(O)); print(f'{len(S)} sources: {skipped} stay alone ({len(no)} names on Qt\'s lists, whole folders {sorted(whole)}), {sum(map(len,G.values()))} in {len(O)-skipped} unity files')
