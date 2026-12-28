# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# matrix.py <compiler>...: outcome of every issue example per compiler. Env ONLY = regex on file names. Writes one line per issue and outcome.
import sys,os,glob,re,concurrent.futures as cf,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from check_issues import run,Q
os.makedirs(Q+'scratch/report/baseline/work/chk',exist_ok=True)
fs=[f for f in sorted(glob.glob(Q+'ftlc-shim/issues/[0-9]*.md')) if re.search(os.environ.get('ONLY','.'),os.path.basename(f))]
cs=[os.path.abspath(x) for x in sys.argv[1:]]; nm=lambda c:os.path.basename(c).replace('ftlc.','')
with cf.ThreadPoolExecutor(4) as ex: R={(f,c):o for f,c,o in ex.map(run,[(f,c) for f in fs for c in cs])}
for f in fs:
    d=collections.OrderedDict()
    for c in cs: d.setdefault(R[f,c],[]).append(nm(c))
    print(os.path.basename(f))
    for o,l in d.items(): print('     ',' '.join(l) if len(l)<12 else f'{len(l)} compilers','=>',o[:170])
