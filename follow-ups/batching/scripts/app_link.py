# app_link.py <compiler> <out> <object dir> <jobs> [more options]  (inside the box): the application's main command, 993 sources + the separate objects, FTLC_NOCACHE unset
import json,os,sys,subprocess
F,out,D,J=sys.argv[1:5]; c=json.load(open(os.environ.get('CMD','<qt>/scratch/forkbuild/agent/app-cmd.json'))); a=c['cmd'][1:]; o=open(D+'/list').read().split('\n'); it=iter(o)
S=os.environ.get('SRCMAP','').split('=')   # SRCMAP=<from>=<to>: read the application's sources from a writable copy
m=lambda x: x.replace(S[0],S[1]) if len(S)==2 else x
a=[y for y in (next(it) if x.endswith('.o') else m(x) for x in a[:a.index('-o')]) if y]
e={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}; e['FTLC_JOBS']=J
sys.exit(subprocess.run([F,'--separate','--time',*sys.argv[5:],*a,'-o',out],cwd=c['cwd'],env=e).returncode)
