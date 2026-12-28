#!/usr/bin/env python3
"""Build Qt's host tools syncqt and moc with ftlc instead of g++, and compare what moc writes with what the g++-built moc writes (316 files)."""
import json,re,subprocess,time,os,sys
P='<qt>/scratch/report/plugins'; W=P+'/w'; K='<qt>/scratch/report/stage/kit'
m=json.load(open(K+'/data/manifest.json')); p=lambda x:x.replace('@qtbase',W+'/qtbase').replace('@build',W+'/build').replace('@kit',K)
CC={'baseline':'<qt>/scratch/report/v050base/work/base/build/ftlc','released':'<qt>/ftlc-0.5.0/ftlc'}
for name,groups in (('syncqt',['syncqt']),('moc',['moc','Bootstrap'])):
    src=[p(f) for g in groups for f in m['host'][g]['files']]; opt=[]
    for g in groups: opt+=[p(x) for x in m['host'][g]['options'] if p(x) not in opt]
    for tag,cc in CC.items():
        t=time.time(); q=subprocess.run(['taskset','-c','8-23',cc,*opt,'-include',K+'/shim/shim.h','-w',*src,'-o',f'{P}/work/tools/{name}-{tag}'],capture_output=True,text=True,env={**os.environ,'FTLC_NOCACHE':'1'})
        print(name,tag,len(src),'files, exit',q.returncode,round(time.time()-t,2),'s',len(re.findall('error:',q.stderr)),'errors',re.findall('.*error:.*',q.stderr)[:3])
for tag in CC:
    moc=f'{P}/work/tools/moc-{tag}'
    if not os.path.exists(moc): continue
    same=diff=0; times=[0,0]
    for t in m['moc']:
        opt=['-D'+x for x in t['defines']]+['-I'+p(x) for x in t['includes']]+['--include',p('@build/host/moc_predefs.h')]
        for o,f in t['jobs']:
            r=[]
            for i,x in enumerate((p('@build/host/bin/moc'),moc)):
                s=time.time(); r.append(subprocess.run([x,*opt,p(f)],capture_output=True).stdout); times[i]+=time.time()-s
            if r[0]==r[1] and r[0]: same+=1
            else: diff+=1
    print('moc built by',tag,': same output',same,'different',diff,'; seconds one after the other: g++ build %.1f, ftlc build %.1f'%tuple(times))
