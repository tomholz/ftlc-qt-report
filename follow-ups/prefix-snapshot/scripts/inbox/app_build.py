# app_build.py <compiler> <out> <object dir> <jobs> <prefix header or -> [more options]  (inside the box)
# The application's main command (CMD, default the 993 sources of agent/app-cmd-O3.json) with the separate objects of <object dir>;
# with a prefix header, the application's own sources (/app/src/src/, except those that match NOPREFIX) come after --prefix=<header>,
# every other source after --no-prefix. FTLC_NOCACHE is unset so that the dependency graph is kept.
import json,os,re,sys,subprocess
F,out,D,J,pre=sys.argv[1:6]; c=json.load(open(os.environ.get('CMD','<qt>/scratch/forkbuild/agent/app-cmd-O3.json'))); a=c['cmd'][1:]; o=open(D+'/list').read().split('\n'); it=iter(o)
src=set(c['src']); no=re.compile(os.environ.get('NOPREFIX',r'modsfilterform\.cpp$')); args=[]; on=False
for x in a[:a.index('-o')]:
    if x.endswith('.o'):
        y=next(it)
        if y: args.append(y)
        continue
    if x in src and pre!='-':
        want='/app/src/src/' in x and not no.search(x)
        if want!=on: args.append('--prefix='+pre if want else '--no-prefix'); on=want
    args.append(x)
e={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}; e['FTLC_JOBS']=J
sys.exit(subprocess.run([F,'--separate','--time',*sys.argv[6:],*args,'-o',out],cwd=c['cwd'],env=e).returncode)
