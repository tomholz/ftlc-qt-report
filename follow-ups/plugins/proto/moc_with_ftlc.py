#!/usr/bin/env python3
"""Build Qt's moc with ftlc instead of g++: all files in one command; then compare its output with that of the g++-built moc on every moc job of the kit."""
import json,re,subprocess,time,os,sys
P='<qt>/scratch/report/plugins'; W=P+'/w'; K='<qt>/scratch/report/stage/kit'
m=json.load(open(K+'/data/manifest.json')); p=lambda x:x.replace('@qtbase',P+'/work/mocqt').replace('@build',P+'/work/mocbuild').replace('@kit',K)
CC={'released':'<qt>/ftlc-0.5.0/ftlc','baseline':'<qt>/scratch/report/v050base/work/base/build/ftlc'}
for tag,cc in CC.items():
    opt=[]; files=[p(f) for g in('moc','Bootstrap') for f in m['host'][g]['files'] if 'qcborstreamwriter' not in f]   # its copy of tinycbor is in moc itself too
    for g in('moc','Bootstrap'): opt+=[p(x) for x in m['host'][g]['options'] if p(x) not in opt and not re.match('-DQT_NO_CAST_(FROM_BYTEARRAY|NOTHING)|-DQT_TYPESAFE_FLAGS',x)]   # one program: QByteArray must be the same class everywhere
    t=time.time(); q=subprocess.run([cc,*opt,'-include',K+'/shim/shim.h','-w',*files,'-o',f'{P}/work/tools/moc-{tag}'],capture_output=True,text=True,env={**os.environ,'FTLC_NOCACHE':'1'})
    print(tag,len(files),'files, exit',q.returncode,'%.1f s'%(time.time()-t),[x.replace(P,'') for x in re.findall('.*error:.*',q.stderr)])
    moc=f'{P}/work/tools/moc-{tag}'
    if q.returncode: continue
    same=diff=0; times=[0,0]
    for t in m['moc']:
        opt=['-D'+x for x in t['defines']]+['-I'+p(x) for x in t['includes']]+['--include',p('@build/host/moc_predefs.h')]
        for o,f in t['jobs']:
            r=[]
            for i,x in enumerate((p('@build/host/bin/moc'),moc)):
                s=time.time(); r.append(subprocess.run([x,*opt,p(f)],capture_output=True).stdout); times[i]+=time.time()-s
            if r[0]==r[1]: same+=1
            else: diff+=1
    print('moc built by',tag,': same output',same,'different',diff,'; seconds one after the other: g++ build %.1f, ftlc build %.1f'%tuple(times))
