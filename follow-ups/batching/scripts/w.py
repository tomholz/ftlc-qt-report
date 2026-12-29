# w.py <name> <compiler> <mode or -> <jobs> [more options] (outside the box): one clean build of the Widgets program, separate objects made before (not timed), then run it
import json,os,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=os.path.realpath(H+'/../../forkbuild'); W=os.environ.get('WORK',B+'/agent/w'); O=B+'/batch/w'; os.makedirs(O,exist_ok=True)
name,F,mode,J=sys.argv[1:5]; F=os.path.abspath(F); c=json.load(open(os.environ.get('CMDW',W+'/widgets-sep24a.cmd.json'))); c=c[c.index('--time')+1:c.index('-o')]
src=[x for x in c if x[0]=='/' and x.endswith(('.cpp','.cc','.cxx','.c'))]; open(O+'/sources','w').write('\n'.join(src))
opt=['--separate','--time']
if mode!='-': subprocess.check_call(['python3',H+'/scripts/groups.py',mode,f'{O}/{name}.batch',O+'/sources',r'/hello\.cpp$']); opt.append(f'--batch={O}/{name}.batch')
out=f'{O}/{name}'
if os.path.exists(out+'.ftlc'): sys.exit(out+' exists: use a new name')
env={**os.environ,'CWD':W+'/build','CAP':os.environ.get('CAP','14G'),'FTLC_JOBS':J}; env.pop('FTLC_NOCACHE',None)
subprocess.call([H+'/scripts/idle.sh','python3',H+'/scripts/fk.py','w-'+name,'env','FTLC_JOBS='+J,F,*opt,*sys.argv[5:],*c,'-o',out],env=env)
t=open(f'{H}/raw/fk-w-{name}.txt',errors='replace').read(); print('\n'.join([l for l in t.split('\n') if 'compiled' in l]+[l[:300] for l in t.split('\n') if 'error' in l][:12]), t.count('error: '),'errors')
if os.path.exists(out): r=subprocess.run([B+'/box.sh','env','QT_QPA_PLATFORM=offscreen',out],cwd=O,capture_output=True,text=True); print('prints',repr(r.stdout),'rc',r.returncode,'size',os.path.getsize(out),flush=True)
