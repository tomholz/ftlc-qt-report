# agg.py <binary> <perf-script.raw> <out.pkl> : resolves samples to (function, file:line) frames, leaf first.
# Every thread is kept. A stack cut off at perf's 127 frames is completed from the previous sample of the same thread.
import sys,subprocess,bisect,pickle,collections
b,raw,out=sys.argv[1:4]
syms=[]
for l in subprocess.run(['nm','-C',b],capture_output=True,text=True).stdout.split('\n'):
    p=l.split(' ',2)
    if len(p)==3 and p[1] in 'tTwW': syms.append((int(p[0],16),p[2]))
syms.sort(); A=[s[0] for s in syms]
S=[];cur=None
for l in open(raw):
    if not l.strip(): continue
    if not l.startswith('\t') and l.rstrip().endswith(':'):
        t,tm=l.split()[:2]; cur=(int(t),float(tm.rstrip(':')),[]); S.append(cur)
    else: cur[2].append(int(l.split()[0],16))
main=S[0][0]; last={}; ok=bad=0; N=[]
for t,tm,st in S:
    if len(st)>=127:
        pv=last.get(t); done=False
        if pv:
            tail=st[-6:]
            for i in range(len(pv)-6,-1,-1):
                if pv[i:i+6]==tail: st=st+pv[i+6:]; done=True; break
        ok+=done; bad+=not done
        if not done: st=st+[0]
    if st and st[-1]!=0: last[t]=st
    if st: N.append((t,tm,st))
addrs=sorted({a-(1 if i else 0) for s in N for i,a in enumerate(s[2])}|{syms[bisect.bisect_right(A,a)-1][0] for s in N for a in s[2] if a>=A[0]})
r=subprocess.run(['addr2line','-e',b],input='\n'.join(hex(a) if a>0 else '0x0' for a in addrs),capture_output=True,text=True).stdout.split('\n')
line={a:x.split('/src/')[-1].split(' (')[0] for a,x in zip(addrs,r)}
import re,os
TREE=sys.argv[4] if len(sys.argv)>4 else None   # source tree: names lambdas after the function that contains them
SRC={}
def enclosing(fl):
    f,_,ln=fl.partition(':')
    if not TREE or not ln.isdigit(): return fl
    if f not in SRC:
        try: SRC[f]=open(os.path.join(TREE,'src',f)).read().split('\n')
        except OSError: SRC[f]=[]
    for i in range(min(int(ln),len(SRC[f]))-1,-1,-1):
        l=SRC[f][i]; m=re.match(r'[A-Za-z].*?([A-Za-z_][\w:~]*)\(',l) or (f.endswith('.h') and re.match(r'    [A-Za-z][^=;]*?([A-Za-z_][\w:~]*)\([^;]*\{$',l))
        if m: return m[1]+' ('+fl+')'
    return fl
sc={}
def res(k):
    if k<=0: return ('[cut]','?','??')
    i=bisect.bisect_right(A,k)-1
    if i<0 or k>A[-1]+200000: return ('[kernel/vdso]','?','??')
    n=syms[i][1].replace('Ftl::(anonymous6)::','').replace('(anonymous6)::','')
    if n.startswith('__lambda') or n.split('::')[-2:-1] and n.split('::')[-2].startswith('__lambda'): n='lambda in '+enclosing(line.get(syms[i][0],'?'))
    n=re.sub(r'<__lambda\d+','<lambda',n)
    return (n,line.get(k,'?'),line.get(syms[i][0],'?').split(':')[0])
R=[];prev={}
for t,tm,st in N:
    f=[]
    for i,a in enumerate(st):
        k=a-(1 if i else 0)
        if k not in sc: sc[k]=res(k)
        f.append(sc[k])
    R.append((t==main,tm,(tm-prev[t])*1000 if t in prev else 0,f)); prev[t]=tm
pickle.dump(R,open(out,'wb'))
print(len(S),'samples;',sum(x[0] for x in R),'on the main thread; deep stacks completed',ok,'not completed',bad)
