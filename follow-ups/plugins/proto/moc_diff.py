import json,subprocess
P='<qt>/scratch/report/plugins'; K='<qt>/scratch/report/stage/kit'
m=json.load(open(K+'/data/manifest.json')); p=lambda x:x.replace('@qtbase',P+'/work/mocqt').replace('@build',P+'/work/mocbuild').replace('@kit',K)
for t in m['moc']:
    opt=['-D'+x for x in t['defines']]+['-I'+p(x) for x in t['includes']]+['--include',p('@build/host/moc_predefs.h')]
    for o,f in t['jobs']:
        q=[subprocess.run([x,*opt,p(f)],capture_output=True) for x in (p('@build/host/bin/moc'),P+'/work/tools/moc-released')]
        if q[0].stdout!=q[1].stdout or not q[0].stdout:
            print(f,[(x.returncode,len(x.stdout),x.stderr.decode()[:200].replace(P,'')) for x in q])
            for i,x in enumerate(q): open(f'{P}/work/md{i}','wb').write(x.stdout)
            print(subprocess.run(['diff',P+'/work/md0',P+'/work/md1'],capture_output=True,text=True).stdout[:400])
