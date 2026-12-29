# split.py <compiler> <outdir> <jobs> <mode>  (inside the box): emulate a prefix snapshot for the application's own sources.
# mode "prefix": write prefix.h (every <...> header the application's sources and headers name, minus those that fail) and compile it alone, 3 times.
# mode "plain" / "with": compile each application source alone, without / with -include prefix.h.  One line per compile in <outdir>/<mode>.phases (FTLC_PHASES).
import json,os,re,subprocess,sys,concurrent.futures as cf
F,D,J,mode=sys.argv[1:5]; J=int(J); os.makedirs(D,exist_ok=True)
c=json.load(open(os.environ.get('CMD','<qt>/scratch/forkbuild/agent/app-cmd-O3.json'))); a=c['cmd'][1:]; a=a[:a.index('-o')]; src=set(c['src'])
opts=[x for x in a if x not in src and not x.endswith('.o')]; opts=[os.environ.get('OPT',x) if x=='-O3' else x for x in opts]; app=[x for x in a if x in src and '/app/src/' in x]
e={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}; e['FTLC_JOBS']='1'
IC=os.path.dirname(os.path.abspath(__file__))+'/icount'
def cc(extra,x,o,ph):   # also appends "<instructions> <user s> <sys s> <source>" to <ph minus .phases>.ic
    t=o+'.ic'; r=subprocess.run([IC,t,F,'--separate','-c',*opts,*extra,x,'-o',o],cwd=c['cwd'],env={**e,'FTLC_PHASES':ph},capture_output=True,text=True,errors='replace')
    open(ph.replace('.phases','.ic'),'a').write(open(t).read().strip()+' '+x+'\n'); os.remove(t); return r.returncode,r.stderr
P=D+'/prefix.h'
if mode=='prefix':
    S='<qt>/app/src/src'; inc={}
    for r,_,fs in os.walk(S):
        if '/test' in r: continue
        for f in fs:
            if f.endswith(('.cpp','.h','.hpp')):
                depth=0
                for l in open(os.path.join(r,f),errors='replace'):
                    s=l.strip()
                    if re.match(r'#\s*if',s): depth+=1
                    elif re.match(r'#\s*endif',s): depth-=1
                    m=re.match(r'#\s*include\s*<([^>]+)>',s)
                    if m and depth<=(1 if f.endswith(('.h','.hpp')) and '#pragma once' not in open(os.path.join(r,f),errors='replace').read() else 0): inc[m.group(1)]=inc.get(m.group(1),0)+1
    hs=sorted(inc); bad=[]
    def ok(h):
        t=f'{D}/t-{abs(hash(h))}.cpp'; open(t,'w').write(f'#include <{h}>\n'); rc,err=cc([],t,t+'.o',D+'/junk.phases'); os.remove(t); return rc==0,err
    with cf.ThreadPoolExecutor(J) as ex: res=list(ex.map(ok,hs))
    good=[h for h,(g,_) in zip(hs,res) if g]; bad=[(h,err.strip().split('\n')[0][:150]) for h,(g,err) in zip(hs,res) if not g]
    while True:
        open(P,'w').write('#pragma once\n'+''.join(f'#include <{h}>\n' for h in good)); open(D+'/prefix.cpp','w').write('#include "prefix.h"\n')
        rc,err=cc(['-I'+D],D+'/prefix.cpp',D+'/prefix.o',D+'/junk.phases')
        if rc==0: break
        print('prefix fails:',err[:600]); sys.exit(1)
    print(len(hs),'headers named,',len(good),'in the prefix; left out:',bad)
    if os.path.exists(D+'/prefix.phases'): os.remove(D+'/prefix.phases')
    if os.path.exists(D+'/prefix.ic'): os.remove(D+'/prefix.ic')
    for i in range(3): cc(['-I'+D],D+'/prefix.cpp',D+'/prefix.o',D+'/prefix.phases')
    print(open(D+'/prefix.phases').read())
elif mode=='prefix2':
    S='<qt>/app/src/src'; hs=sorted(os.path.join(r,f) for r,_,fs in os.walk(S) if '/test' not in r for f in fs if f.endswith('.h'))
    def ok(h):
        t=f'{D}/u-{abs(hash(h))}.cpp'; open(t,'w').write(f'#include "{h}"\n'); rc,err=cc(['-include',P],t,t+'.o',D+'/junk.phases'); os.remove(t); return rc==0,err
    with cf.ThreadPoolExecutor(J) as ex: res=list(ex.map(ok,hs))
    good=[h for h,(g,_) in zip(hs,res) if g]; bad=[(os.path.basename(h),err.strip().split('\n')[0][:120]) for h,(g,err) in zip(hs,res) if not g]
    while True:
        open(D+'/prefix2.h','w').write('#pragma once\n#include "prefix.h"\n'+''.join(f'#include "{h}"\n' for h in good)); open(D+'/prefix2.cpp','w').write('#include "prefix2.h"\n')
        rc,err=cc(['-I'+D],D+'/prefix2.cpp',D+'/prefix2.o',D+'/junk.phases')
        if rc==0: break
        m=re.search(r'(/home/\S+?\.h):\d+',err); 
        if not m or m.group(1) not in good: print('prefix2 fails:',err[:600]); sys.exit(1)
        bad.append((os.path.basename(m.group(1)),err.strip().split('\n')[0][:120])); good.remove(m.group(1))
    print(len(hs),'application headers,',len(good),'in prefix2; left out:',bad)
    if os.path.exists(D+'/prefix2.phases'): os.remove(D+'/prefix2.phases')
    if os.path.exists(D+'/prefix2.ic'): os.remove(D+'/prefix2.ic')
    for i in range(3): cc(['-I'+D],D+'/prefix2.cpp',D+'/prefix2.o',D+'/prefix2.phases')
    print(open(D+'/prefix2.phases').read())
else:
    ph=f'{D}/{mode}.phases'
    for q in (ph,ph.replace('.phases','.ic')):
        if os.path.exists(q): os.remove(q)
    extra=['-include',D+'/'+os.environ.get('PFX','prefix')+'.h'] if mode.startswith('with') else []
    def one(x):
        rc,err=cc(extra,x,f'{D}/{mode}-{abs(hash(x))}.o',ph); return x,rc,err
    with cf.ThreadPoolExecutor(J) as ex: res=list(ex.map(one,app))
    f=[(x,err.strip().split('\n')[0][:200]) for x,rc,err in res if rc]; print(mode,len(app),'sources,',len(f),'failed'); [print('  ',os.path.basename(x),m) for x,m in f]
