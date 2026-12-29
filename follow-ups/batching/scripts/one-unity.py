# one-unity.py <compiler> <file> [fsyntax]: compile one unity file with the application's options
import json,subprocess,sys
c=json.load(open('<qt>/scratch/forkbuild/agent/app-cmd-O3.json')); s=set(c['src']); a=[x for x in c['cmd'][1:] if x not in s and not x.endswith('.o')]; a=a[:a.index('-o')] if '-o' in a else a
a=[x for x in a if x not in('--time','--separate') and not (sys.argv[1]=='g++' and x.startswith(('-ferror','--color')))]
r=subprocess.run([sys.argv[1],*sys.argv[3:],*a,'-fsyntax-only',sys.argv[2]],cwd=c['cwd'],capture_output=True,text=True); e=[l for l in r.stderr.split('\n') if 'error' in l]; print(sys.argv[1].split('/')[-4:],'rc',r.returncode,len(e),e[:4] or r.stderr[-300:])
