# verify.py: takes every code block out of each finished draft, writes the named files into a new empty directory, runs the
# command blocks there exactly as written (released compiler first in PATH), and applies the reference patch to the clean source
import glob,os,re,subprocess,sys,tempfile
# FTLC: folder that holds the released `ftlc`; FTLC_SRC: folder that holds its clean `src`
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
env={**os.environ,'PATH':os.environ['FTLC']+':'+os.environ['PATH']}; env.pop('FTLC_NOCACHE',None)
for f in sorted(glob.glob(R+'[0-9]*.md')):
    if len(sys.argv)>1 and os.path.basename(f)[:2] not in sys.argv[1:]: continue
    n=os.path.basename(f)[:2]; d=tempfile.mkdtemp(prefix=f'v{n}-',dir=os.environ.get('TMPDIR','/tmp')+'/')
    print('=====',os.path.basename(f)); s=open(f).read()
    if n in('77','86'):  # these say "from the issue"
        for g in os.listdir(R+'repro-'+n): open(d+'/'+g,'w').write(open(R+'repro-'+n+'/'+g).read())
    blocks=re.findall(r'^```(\w*)\n(.*?)^```$',s,re.S|re.M); isfile=lambda b:re.match(r'(?:#|//) ([\w-]+\.(?:py|sh|cpp|h|c))\b',b[1])
    for lang,b in sorted(blocks,key=lambda b:not isfile(b)):  # files first
        m=re.match(r'(?:#|//) ([\w-]+\.(?:py|sh|cpp|h|c))\b',b)
        if lang=='diff':
            p=subprocess.run(['patch','-p0','--dry-run','-d',os.environ['FTLC_SRC']],input=b,text=True,capture_output=True); print('patch',p.returncode,p.stdout.replace('\n','; '))
            assert b==open(f'{R}repro-{n}/reference.patch').read()
        elif m: open(d+'/'+m[1],'w').write(b); assert open(f'{R}repro-{n}/{m[1]}').read()==b
        elif not lang and re.match(r'(python3|ftlc|sh|FTLC_NOCACHE)',b) and not b.startswith('ftlc:'):
            for line in b.splitlines():
                p=subprocess.run(['/usr/bin/time','-f','[%e s, %M KB]','bash','-c',line],cwd=d,env=env,capture_output=True,text=True)
                e=p.stderr.strip().splitlines(); print('$',line,'->',p.returncode,e[-1] if 'ftlc' in line else ''); o=(p.stdout+'\n'.join(x for x in e[:-1] if not x.startswith('Command exited'))).rstrip()
                if o: print(o)
                if 'error' in o: # every quoted message must be what was printed
                    q=[x for l2,x in re.findall(r'^```(\w*)\n(.*?)^```$',s,re.S|re.M) if 'error:' in x and not l2]
                    print('quoted:',any(x.rstrip('\n').split('\nexit')[0] in o for x in q))
