# appsum.py <app-out txt>...: one line per whole-app run. perf scales each count by enabled/running time, so instructions = sum(count * running share)
import re,sys,os
for f in sys.argv[1:]:
    o=open(f,errors='replace').read(); g=lambda p:(lambda m:float(m[1]) if m else 0)(re.search(p,o))
    n=sum(float(a.replace(',',''))*float(p)/100 for a,p in re.findall(r'([\d,]+)\s+cpu_\w+/instructions/u\s+(?:#.*?)?\(([\d.]+)%\)',o))/1e9
    print(f"{os.path.basename(f)[:-4]:14s} rc {g(r'rc (\d+)'):.0f} lex {g(r'lex . preprocess +([\d.]+)')/1e6:5.1f} parse {g(r'parse . sema +([\d.]+)')/1e6:5.1f} opt {g(r'optimize . codegen +([\d.]+)')/1e6:5.1f} wall {g(r'WALL ([\d.]+)'):6.1f} user {g(r'CPU ([\d.]+)'):6.1f} sys {g(r' sys ([\d.]+)'):5.1f} Ginstr {n:7.1f} peak {g(r'PEAK (\d+)')/1048576:5.2f} GB")
