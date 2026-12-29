# grp.py <compiler> <out> <prefix header or -> <source>...  (inside the box): the driver's --separate build of some of the
# application's sources with the application's options; the link fails for lack of Qt (ignored), the objects stay in <out>.ftlc/.
# Sources named '@file' are read from a file; a source written as '!path' gets --no-prefix. Environment: FTLC_PREFIX, FTLC_JOBS, CMD, OPTS (more options).
import json,os,subprocess,sys
F,out,pre=sys.argv[1:4]; srcs=[]
for s in sys.argv[4:]: srcs+= open(s[1:]).read().split() if s[0]=='@' else [s]
c=json.load(open(os.environ.get('CMD','<qt>/scratch/forkbuild/agent/app-cmd-O3.json'))); a=c['cmd'][1:]; a=a[:a.index('-o')]; src=set(c['src'])
opts=[y for y in a if y not in src and not y.endswith('.o')]
with_p=[s for s in srcs if s[0]!='!']; no_p=[s[1:] for s in srcs if s[0]=='!']
args=[F,'--separate',*os.environ.get('OPTS','').split(),*opts]+([] if pre=='-' else ['--prefix='+pre])+with_p+(['--no-prefix']+no_p if no_p else [])+['-o',out]
e={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}
r=subprocess.run(args,cwd=c['cwd'],env=e,stderr=subprocess.PIPE,text=True)
err=[l for l in r.stderr.splitlines() if 'undefined' not in l and 'referenced' not in l]
sys.stderr.write('\n'.join(err[:int(os.environ.get('ERRLINES','30'))])+'\n'); sys.exit(0)
