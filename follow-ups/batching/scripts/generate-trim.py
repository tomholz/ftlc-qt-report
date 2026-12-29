# generate-trim.py <configured folder>: make only the generated files (forwarding headers, moc output, resources, Wayland protocol code) that the application's commands name; nothing else is compiled
import json,os,subprocess,sys
D=os.path.realpath(sys.argv[1]); A='<qt>/scratch/forkbuild/agent/'; J=lambda f: json.load(open(A+f))
g={x for x in J('app-cmd-O3.json')['src']+J('tests-cmd-O3.json')['src']+[u['path'] for f in ('objects.json','objects-tests.json') for u in J(f)] if '/build-ftlc24/' in x}
box=['bwrap','--unshare-net','--die-with-parent','--ro-bind','/','/','--dev','/dev','--proc','/proc','--tmpfs','/tmp','--bind',D,D,'--setenv','HOME',D,'--setenv','FTLC_JOBS','1','--chdir',D]
allt={l.split(':')[0] for l in subprocess.run(['ninja','-C',D,'-t','targets','all'],capture_output=True,text=True).stdout.split('\n')}
want=[t for t in allt if t.startswith('src/') and t.endswith('_autogen') and 'CMakeFiles' not in t and '/tools/' not in t]
rel=[x.split('/build-ftlc24/')[1] for x in g]; files=[r for r in rel if r in allt and not r.endswith('mocs_compilation.cpp')]; files+=[D+'/'+r for r in rel if r not in allt and D+'/'+r in allt]
hdr=sorted(t for t in allt if t.startswith('src/') and 'CMakeFiles' not in t and t.endswith(('.h','.cpp','.c','.moc')) and ('/plugins/platforms/wayland/' in t or t.startswith('src/corelib/')))
# ninja would first compile the libraries that a plugin's moc step is ordered after, so run each target's own command (the last line of `ninja -t commands`)
def own(t): return subprocess.run(['ninja','-C',D,'-t','commands','-s',t],capture_output=True,text=True).stdout.split('\n')[-2:]
r=subprocess.run([*box,'ninja','-j4','sync_headers','thirdparty_sync_headers'],capture_output=True,text=True); print(r.stdout[-200:],r.returncode)
lib=['corelib','gui','network','widgets','sql','testlib']; want.sort(key=lambda t:(0 if t.split('/')[1] in lib else 1,lib.index(t.split('/')[1]) if t.split('/')[1] in lib else t.count('/')))
for turn in range(3): # moc of a target reads files that another command of the same list makes
  seen=set(); failed=[]
  for t in [*files,*hdr,*want]:
      if not any(k in t for k in ('/wayland','/offscreen','/sqlite','/openssl','imageformats')) and '/plugins/' in t: continue
      c='\n'.join(own(t+('/timestamp' if t.endswith('_autogen') and t+'/timestamp' in allt else ''))).strip()
      if not c or c in seen: continue
      seen.add(c); r=subprocess.run([*box,'bash','-c',c],capture_output=True,text=True)
      if r.returncode: failed.append((t,(r.stdout+r.stderr)[-300:]))
  if not failed: break
for f in failed: print('FAIL',*f)
print('still missing (features switched off):',[r for r in rel if not os.path.exists(D+'/'+r)])
