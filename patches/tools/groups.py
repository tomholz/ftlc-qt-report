# groups.py <old tree> <new tree>: list every group of changed lines (no context), numbered per file
import sys,os,difflib
def groups(a,b):
    # plain `diff` groups: (old start, old lines, new lines)
    import subprocess,re,tempfile
    r=subprocess.run(['diff',a,b],capture_output=True,text=True,errors='surrogateescape').stdout
    A=open(a,errors='surrogateescape').read().split('\n');B=open(b,errors='surrogateescape').read().split('\n')
    out=[]
    for m in re.finditer(r'^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$',r,re.M):
        a1=int(m[1]);a2=int(m[2] or a1);b1=int(m[4]);b2=int(m[5] or b1)
        if m[3]=='a': out.append((a1,[],B[b1-1:b2]))
        elif m[3]=='d': out.append((a1-1,A[a1-1:a2],[]))
        else: out.append((a1-1,A[a1-1:a2],B[b1-1:b2]))
    return out,A
if __name__=='__main__':
    o,n=sys.argv[1:3]
    for d,_,fs in sorted(os.walk(n)):
        for f in sorted(fs):
            if f.endswith('.orig'): continue
            p=os.path.relpath(os.path.join(d,f),n)
            g,_a=groups(os.path.join(o,p),os.path.join(n,p))
            for k,(at,x,y) in enumerate(g):
                print(f'## {p}:{k} @{at+1} -{len(x)} +{len(y)}')
                for l in (x+y if len(x)+len(y)<=0 else [('-'+l) for l in x[:3]]+[('+'+l) for l in y[:3]]): print('   ',l[:150])
