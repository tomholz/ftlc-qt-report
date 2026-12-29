# mk.py <name> <hunks, e.g. 0,1,4> [a] [b]: tree cand/<name>/src = clean 0.5.5 + the chosen hunks of the agent's issue-119.patch (+ my edits a: clean-up, b: search) + the other four parts
import re,subprocess,shutil,sys,os
Q='<qt>/scratch/'; name,hs,ed=sys.argv[1],[int(x) for x in sys.argv[2].split(',') if x],sys.argv[3:]
P=open(Q+'report/v055/fix119/patches/issue-119.patch').read(); hunks=[]
for f in [f for f in re.split(r'(?m)^(?=--- a/)',P) if f]:
    head,*h=re.split(r'(?m)^(?=@@ )',f); hunks+=[(head,x) for x in h]
d='cand/'+name; os.makedirs(d); shutil.copytree(Q+'src055-clean/src',d+'/src')
def ap(text,what):
    r=subprocess.run(['patch','-p1','-s','--no-backup-if-mismatch'],input=text,text=True,cwd=d,capture_output=True)
    assert r.returncode==0,(what,r.stdout)
for j in hs: ap(hunks[j][0]+hunks[j][1],j)
E2={'a':('src/front/parser.cpp',"&& in_tu_main(f->loc))))","&& in_tu_main(f->loc) && !in_group_header(f->loc))))"),
    'b':('src/front/sema_overload.cpp',"const bool file_static = decl_internal_ && in_tu_main(loc);","const bool file_static = decl_internal_ && in_tu_main(loc) && !in_group_header(loc);")}
for e in ed:
    p,a,b=E2[e]; s=open(d+'/'+p).read(); assert s.count(a)==1; open(d+'/'+p,'w').write(s.replace(a,b))
if not os.environ.get('ALONE'):
    for n in ['issue-116','issue-116c','issue-1040','enumerator-struct']: ap(open(Q+f'report/v055/patches/{n}.patch').read(),n)
