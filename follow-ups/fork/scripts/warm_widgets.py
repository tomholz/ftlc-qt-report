# warm_widgets.py <kit name> <label>: rebuilds of the Widgets program after edits, same command and output path as the clean build; two runs per edit (edit, then a second new edit)
import json,os,subprocess,sys,re
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A='<qt>/scratch/forkbuild/agent'; W=A+'/w'; n,lab=sys.argv[1:3]
cmd=json.load(open(f'{W}/widgets-{n}.cmd.json')); prog=cmd[cmd.index('-o')+1]
def fk(name,c,cwd): 
    r=subprocess.run(['python3',H+'/scripts/fk.py',name,*c],env={**os.environ,'CWD':cwd,'CAP':'10G','FTLC_JOBS':os.environ.get('FTLC_JOBS','24')},capture_output=True,text=True); return json.loads(r.stdout.strip().split('\n')[-1]),open(f'{H}/raw/fk-{name}.txt',errors='replace').read()
def build(what):
    o,t=fk(f'{lab}-{what}',cmd,W+'/build'); m=[l for l in t.split('\n') if 'compiled' in l]
    p,out=fk(f'{lab}-{what}-run',['env','QT_QPA_PLATFORM=offscreen',prog],A); print(f"{lab} {what}: rc {o['rc']} wall {o['wall']} cpu {o['cpu']} peak {o['anon_peak_GiB']} | {' '.join(m)} | prints {[l for l in out.split(chr(10)) if l.startswith(('label','color'))]}",flush=True)
def edit(f,a,b):
    s=open(f).read(); assert a in s,(f,a); open(f,'w').write(s.replace(a,b,1))
hello=A+'/kit/hello.cpp'; qc=W+'/qtbase/src/gui/painting/qcolor.cpp'; wp=W+'/qtbase/src/widgets/kernel/qwidget_p.h'
build('nothing-1'); build('nothing-2')
edit(hello,'#223344','#004422'); build('hello-1'); edit(hello,'#004422','#223344'); build('hello-2')
s=open(qc).read(); i=s.index('QString QColor::name('); j=s.index('{',i)
for k in (1,2): open(qc,'w').write(s[:j+1]+f' static volatile int edited_{k} = {k}; (void)edited_{k};'+s[j+1:]); build(f'qcolor-{k}')
open(qc,'w').write(s); h=open(wp).read(); i=h.rindex('#endif')
for k in (1,2): open(wp,'w').write(h[:i]+f'inline int edited_header_{k}() {{ return {k}; }}\n'+h[i:]); build(f'qwidget_p-{k}')
open(wp,'w').write(h)
