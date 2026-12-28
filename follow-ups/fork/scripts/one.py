# one.py <compiler> <widgets|app> <mode: syntax|S> <file substring>: one source file alone, 8 GB cap, --time
import json,os,subprocess,sys
Q='<qt>/scratch'
F,w,mode,sub=sys.argv[1:5]
d=json.load(open(Q+('/cache/w6.json' if w=='widgets' else '/app-cmd.json'))); c=d['cmd'][1:]
src=set(d['src']); flags=[a for a in c[:c.index('-o')] if a not in src and not a.endswith('.o')]
f=[a for a in d['src'] if sub in a][0]
m=['-fsyntax-only'] if mode=='syntax' else ['-S','-o',Q+'/report/fork/work/one.s']
r=subprocess.run(['systemd-run','--user','--scope','-q','-p','MemoryMax=8G','-p','MemorySwapMax=0','/usr/bin/time','-f','WALL %e CPU %U sys %S PEAK %M KB',F,'--time','-j1',*flags,*m,f],cwd=d['cwd'],env={**os.environ,'FTLC_NOCACHE':'1','FTLC_MEMLOG':'1'},capture_output=True,text=True)
print(f,len(flags),'rc',r.returncode); print((r.stdout+r.stderr)[-2500:])
