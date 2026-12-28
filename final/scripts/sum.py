# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# sum.py <raw file>...: one line per run
import re,sys,os
def read(f):
    o=re.sub(r'\x1b\[[0-9;]*m','',open(f,errors='replace').read()); d={}
    def g(p,k=1.0):
        m=re.search(p,o); return float(m[1])/k if m else 0
    d['rc']=int(g(r'\nrc (-?\d+)') if re.search(r'\nrc (-?\d+)',o) else -99)
    for k,p in dict(lex=r'lex . preprocess',parse=r'parse . sema',lower=r'lower to \S+',opt=r'optimize . codegen',write=r'write ob\S*').items(): d[k]=g(p+r' +([\d.]+)',1e6)
    d['wall']=g(r'WALL ([\d.]+)'); d['user']=g(r'CPU ([\d.]+)'); d['sys']=g(r' sys ([\d.]+)'); d['peak']=g(r'PEAK (\d+)',1048576)
    d['ins']=sum(float(a.replace(',',''))*float(p or 100)/100 for a,p in re.findall(r'([\d,]+)\s+cpu_\w+/instructions/u[^\n(]*(?:\(([\d.]+)%\))?',o))/1e9
    d['err']=len(re.findall(r'error:',o)); d['load']=re.search(r'load (\S+)',o)[1]; d['avail']=g(r'available (\d+)')
    return d
if __name__=='__main__':
    for f in sys.argv[1:]:
        d=read(f); p=f.replace('raw/','work/out/',1)
        print(f"{os.path.basename(f)[:-4]:9s} rc {d['rc']} err {d['err']} wall {d['wall']:6.1f} lex {d['lex']:5.2f} parse {d['parse']:6.2f} lower {d['lower']:5.2f} opt {d['opt']:5.2f} write {d['write']:5.2f} user {d['user']:6.1f} sys {d['sys']:5.1f} peak {d['peak']:6.2f} GiB Ginstr {d['ins']:7.1f} load {d['load']}")
