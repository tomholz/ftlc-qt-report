# w1.py <name> <command file>: the Widgets program with our one-command compiler (forkbuild/agent/bin/l4, everything on)
import json,os,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=os.path.realpath(H+'/../../forkbuild'); n,C=sys.argv[1:3]; c=json.load(open(C)); out=f'{B}/batch/w/{n}'; c[-1]=out; c[0]=B+'/agent/bin/l4'
W=os.environ.get('WORK',B+'/agent/w'); env={**os.environ,'CWD':W+'/build','CAP':'14G'}
subprocess.call([H+'/scripts/idle.sh','python3',H+'/scripts/fk.py','w-'+n,*c],env=env); t=open(f'{H}/raw/fk-w-{n}.txt',errors='replace').read(); print(t.count('error: '),'errors',t[-300:].strip() if 'error' in t else '')
r=subprocess.run([B+'/box.sh','env','QT_QPA_PLATFORM=offscreen',out],cwd=B+'/batch/w',capture_output=True,text=True); print('prints',repr(r.stdout),'size',os.path.getsize(out),flush=True)
