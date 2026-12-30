#!/usr/bin/env python3
# two.py <compiler> <file>...: the Widgets command's options with only the given sources (paths as given, or names from the reduced list); prints the errors
import json,subprocess,sys,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); cc=sys.argv[1]; files=[os.path.abspath(x) for x in sys.argv[2:]]
c=json.load(open(H+'/work/recheck-w/widgets-new-release.cmd.json')); i=next(i for i,x in enumerate(c) if x.endswith('/ftlc')); c=c[i+1:c.index('-o')]
opts=[x for x in c if not (x.startswith('/') and x.endswith(('.cpp','.cc','.o')))]
r=subprocess.run([cc,*opts,*files,'-o',H+'/work/two.out'],cwd=H+'/work/recheck-w/build',capture_output=True,text=True,errors='replace',env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'6'})
import re
o=re.sub(r'\x1b\[[0-9;]*m','',r.stderr+r.stdout); e=[l for l in o.split('\n') if 'error:' in l and 'undefined' not in l][:int(os.environ.get('N','4'))]
print('\n'.join(x.replace(H,'<v057>')[:230] for x in e) or 'no compile error'); 
