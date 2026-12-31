#!/usr/bin/env python3
# sub.py <compiler> <file name part>...: the Widgets command (work/wk) with only the sources whose path ends with one of the parts, no objects, -O0, linked
import json,subprocess,sys,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); c=json.load(open(H+'/work/wk/widgets-b59.try2.cmd.json')); i=next(i for i,x in enumerate(c) if x.endswith('/ftlc')); c=c[i+1:c.index('-o')]
s=lambda x: x.startswith('/') and x.endswith(('.cpp','.cc','.o')); w=sys.argv[2:]
src=sorted((x for x in c if s(x) and (w==['all'] or any(x.endswith('/'+p) for p in w))),key=lambda x:0 if w==['all'] else [x.endswith('/'+p) for p in w].index(True))
r=subprocess.run([os.path.abspath(sys.argv[1]),*[x for x in c if not s(x) and x!='--time'],'-O0','-o',os.environ.get('OUT','/dev/null'),*src],cwd=H+'/work/wk/build',capture_output=True,text=True,errors='replace',env={**os.environ,'FTLC_NOCACHE':'1'})
import re; o=re.sub(r'\x1b\[[0-9;]*m','',r.stderr); o='\n'.join(l for l in o.split('\n') if 'DBG' in l or 'multiple definition' in l) if os.environ.get('G') else o; print(len(src),'files, exit',r.returncode); print(o[:int(os.environ.get('N','1500'))])
