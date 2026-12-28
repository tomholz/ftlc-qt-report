# sum.py [pattern]: one line per run in raw/widgets
import glob,re,sys,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
print(f"{'run':22}{'wall':>7}{'lex':>6}{'parse':>7}{'opt':>6}{'user':>7}{'peak GB':>9}{'Ginstr':>8}{'Gcycles':>8}  output")
for f in sorted(glob.glob(f'{P}/raw/widgets/{sys.argv[1] if len(sys.argv)>1 else "*"}.txt'),key=os.path.getmtime):
    t=open(f).read()
    def g(p,d='0'):
        m=re.search(p,t); return float(m[1] if m else d)
    sha=re.search(r'sha256 (\w+)',t)
    print(f"{os.path.basename(f)[:-4]:22}{g(r'WALL ([\d.]+)'):7.1f}{g(r'lex \+ preprocess\s+([\d.]+)')/1e6:6.1f}{g(r'parse \+ sema\s+([\d.]+)')/1e6:7.1f}{g(r'codegen\s*([\d.]+)')/1e6:6.1f}{g(r'USER ([\d.]+)'):7.1f}{g(r'PEAK (\d+)')/1048576:9.2f}{g(r'instructions/u (\d+)')/1e9:8.1f}{g(r'cycles/u (\d+)')/1e9:8.1f}  {sha[1] if sha else '?'} {re.search(r'load before (\S+)',t)[1] if 'load before' in t else ''}")
