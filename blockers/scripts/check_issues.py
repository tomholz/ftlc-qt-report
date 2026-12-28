# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# check_issues.py <ftlc> [<ftlc> ...]: runs the example of every issue draft with each compiler and prints the outcomes
import sys,re,os,glob,subprocess,tempfile,concurrent.futures as cf
Q=os.environ['QT_ROOT']+'/'
num={}
for l in open(Q+'ftlc-shim/BUGS.md'):
    pass
def run(a):
    f,c=a; t=open(f).read(); w=tempfile.mkdtemp(dir=Q+'scratch/report/blockers/work/chk'); os.makedirs(w+'/bin'); os.symlink(c,w+'/bin/ftlc')
    m=re.search(r'\*\*Command.*?\n```\w*\n(.*?)```',t,re.S); n=0
    for b in re.finditer(r'```(?:c|cpp|c\+\+|sh|h|hpp)\n(.*?)```',t,re.S):
        k=re.match(r'(?://|#|/\*)\s*([\w.+-]+\.(?:c|cpp|cc|h|hpp|sh|inc|py))\b',b[1])
        if k: open(f'{w}/{k[1]}','w').write(b[1]); n+=1
    for b in re.finditer(r'```python\n(.*?)```',t,re.S):
        if b[1].startswith('# gen.py'): open(w+'/gen.py','w').write(b[1]); n+=1
    if m and not n:  # one unnamed source: its name is in the command
        b=re.search(r'```(?:c|cpp|c\+\+)\n(.*?)```',t,re.S); k=re.search(r'[\w.+-]+\.(?:cpp|cc|c)\b',m[1])
        if b and k: open(f'{w}/{k[0]}','w').write(b[1]); n=1
    if not m or not n: return f,c,'NO EXAMPLE'
    env={**os.environ,'PATH':w+'/bin:'+os.environ['PATH'],'FTLC_NOCACHE':'1','FTLC_JOBS':'3'}
    try: r=subprocess.run(['bash','-c','ulimit -v 16000000 -c 0; '+m[1]],cwd=w,env=env,capture_output=True,text=True,errors='replace',timeout=100)
    except subprocess.TimeoutExpired: return f,c,'TIMEOUT'
    e=[x for x in r.stderr.split('\n') if 'error' in x or 'fault' in x.lower()]
    return f,c,f'rc {r.returncode} out={r.stdout.strip()[:60]!r} {re.sub(chr(27)+".*?m","",e[0])[:110] if e else ""}'
if __name__=='__main__':
    os.makedirs(Q+'scratch/report/blockers/work/chk',exist_ok=True); fs=[f for f in sorted(glob.glob(Q+'ftlc-shim/issues/[0-9]*.md')) if re.search(os.environ.get('ONLY','.'),os.path.basename(f))]; cs=[os.path.abspath(x) for x in sys.argv[1:]]
    with cf.ThreadPoolExecutor(5) as ex: R={(f,c):o for f,c,o in ex.map(run,[(f,c) for f in fs for c in cs])}
    for f in fs:
        o=[R[f,c] for c in cs]; print(('CHANGED ' if len(set(o))>1 else 'same    ')+os.path.basename(f)[:60]); [print('      ',x) for x in dict.fromkeys(o)]
