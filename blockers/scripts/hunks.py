# hunks.py <clean src> <fixed src> [list]: zero-context change regions between two trees, numbered in file order
import sys,os,difflib
def regions(a,b):
    R=[]
    for d,_,fs in sorted(os.walk(b)):
        for f in sorted(fs):
            p=os.path.relpath(os.path.join(d,f),b); x=os.path.join(a,p)
            if f.endswith(('.orig','.rej')) or not os.path.exists(x): continue
            A=open(x,'rb').read(); B=open(os.path.join(b,p),'rb').read()
            if A==B: continue
            A=A.decode('latin1').splitlines(True); B=B.decode('latin1').splitlines(True)
            for t,i,j,k,l in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
                if t!='equal': R.append((len(R),p,i,j,k,l,A[i:j],B[k:l]))
    return R
if __name__=='__main__':
    for n,p,i,j,k,l,o,w in regions(sys.argv[1],sys.argv[2]):
        print(f'#{n} {p}:{i+1} -{len(o)} +{len(w)}  '+(''.join(w or o)).strip().split('\n')[0][:130])
