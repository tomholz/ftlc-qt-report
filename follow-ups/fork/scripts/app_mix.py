# app_mix.py <compiler> <cmd.json> <out> <object dir> <opt> <test>... -- <substring>...  (inside the box): sources whose path has a substring are compiled with <opt> as objects, everything else stays cached; then runs the tests
import json,os,sys,subprocess
F,C,out,D,opt=sys.argv[1:6]; i=sys.argv.index('--'); T,S=sys.argv[6:i],sys.argv[i+1:]; c=json.load(open(C)); a=c['cmd'][1:]; it=iter(open(D+'/list').read().split('\n'))
a=[next(it) if x.endswith('.o') else x for x in a[:a.index('-o')]]; src=set(c['src']); opts=[x for x in a if x not in src and not x.endswith('.o')]
e={k:v for k,v in os.environ.items() if k!='FTLC_NOCACHE'}; e['FTLC_JOBS']='24'; os.makedirs('/tmp/m',exist_ok=True); b=[]
for n,x in enumerate(a):
    if x in src and any(s in x for s in S):
        o=f'/tmp/m/{n}.o'; subprocess.run([F,'--separate','-c',*[z for y in opts for z in (opt.split() if y=='-O3' else [y])],*(['-I'+os.path.dirname(x),os.environ['REPL']] if 'REPL' in os.environ else [x]),'-o',o],cwd=c['cwd'],env=e,check=True); b.append(o)
    else: b.append(x)
r=subprocess.run([F,'--separate','--time',*b,'-o',out],cwd=c['cwd'],env=e,capture_output=True,text=True); print(S,[l for l in r.stderr.split('\n') if 'compiled' in l or 'error' in l][:3])
os.makedirs('/tmp/r',exist_ok=True)
for t in T:
    r=subprocess.run(['timeout','40',out,*t.split()],env=dict(PATH='/usr/bin',HOME='/tmp/r',QT_QPA_PLATFORM='offscreen',QT_QPA_FONTDIR='/usr/share/fonts/google-noto',LANG='C.UTF-8',XDG_RUNTIME_DIR='/tmp/r'),cwd='/tmp/r',capture_output=True,text=True,errors='replace'); print(' ',t,r.returncode,[l for l in (r.stdout+r.stderr).split('\n') if l.startswith(('Totals','DBG'))][:14])
