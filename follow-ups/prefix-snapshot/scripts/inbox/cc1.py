# cc1.py <compiler> <source> <object> [extra options...]  (inside the box): compile one source with the application's options, alone
import json,os,subprocess,sys
F,x,o=sys.argv[1:4]; extra=sys.argv[4:]
c=json.load(open(os.environ.get('CMD','<qt>/scratch/forkbuild/agent/app-cmd-O3.json'))); a=c['cmd'][1:]; a=a[:a.index('-o')]; src=set(c['src'])
opts=[y for y in a if y not in src and not y.endswith('.o')]
e={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}; e.setdefault('FTLC_JOBS','1')
sys.exit(subprocess.run([F,'--separate','-c',*opts,*extra,x,'-o',o],cwd=c['cwd'],env=e).returncode)
