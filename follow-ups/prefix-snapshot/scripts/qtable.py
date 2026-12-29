#!/usr/bin/env python3
# qtable.py names...: table.py reading the copies in raw/edits (names as there, without the leading ed-)
# Columns: sources compiled; user-space instructions of everything the build ran (the command's process tree from icount, plus,
# when a resident snapshot compiled, the FTLC_COUNT lines of its children, which are not in the command's tree); wall; CPU of the
# whole cgroup; anonymous memory of the cgroup at the peak minus before the step ("added"), and before the step ("held").
import json,os,re,sys,statistics as st
W='<qt>/scratch/report/instant/prefix/raw/edits'
names=sys.argv[1:] or ['me0','me1','me2','ms1','ms2']
def rows(n):
    d=f'{W}/ed-{n}'; out=[]
    for l in open(d+'/steps.jsonl'):
        o=json.loads(l); lab=o['label']
        ic=int(open(f'{d}/ic-{lab}.txt').read().split()[0]) if os.path.exists(f'{d}/ic-{lab}.txt') else 0
        cnt={}
        if os.path.exists(f'{d}/count-{lab}.txt'):
            for c in open(f'{d}/count-{lab}.txt'):
                q=c.split()
                if q[0] in ('forked','reap','server'): continue
                cnt.setdefault(q[0],[]).append(int(q[1]))
        resident='child' in cnt and 'prefix' not in cnt
        if resident: ic+=sum(cnt['child'])
        m=re.search(r'(\d+)/(\d+) compiled, scan ([\d.]+) ms, compile ([\d.]+) ms, load ([\d.]+) ms, link ([\d.]+) ms',' '.join(o['out']))
        out.append(dict(label=lab,rc=o['rc'],n=int(m.group(1)) if m else -1,ic=ic,wall=o['wall'],cpu=o['cpu'],added=o['anon_peak_MiB']-o['anon_before_MiB'],held=o['anon_before_MiB'],
                        compile=float(m.group(4)) if m else 0,link=float(m.group(5))+float(m.group(6)) if m else 0,resident=resident,load=o['load'],
                        kids=len(cnt.get('child',[])),kidsum=sum(cnt.get('child',[])),prefix=sum(cnt.get('prefix',[])),alone=len(cnt.get('alone',[]))))
    return out
for n in names:
    if not os.path.exists(f'{W}/ed-{n}/steps.jsonl'): continue
    print(f'== {n}')
    print('  %-17s %4s %10s %8s %8s %8s %8s  %9s %8s  %s'%('step','n','instr e9','wall s','cpu s','added MB','held MB','compile ms','link ms','how'))
    for r in rows(n):
        how=('resident snapshot, %d children %.3fe9'%(r['kids'],r['kidsum']/1e9) if r['resident'] else
             'new snapshot %.3fe9 + %d children %.3fe9'%(r['prefix']/1e9,r['kids'],r['kidsum']/1e9) if r['prefix'] else '%d alone'%r['alone'] if r['alone'] else '')
        print('  %-17s %4d %10.3f %8.3f %8.2f %8.0f %8.0f  %9.1f %8.1f  %s%s'%(r['label'],r['n'],r['ic']/1e9,r['wall'],r['cpu'],r['added'],r['held'],r['compile'],r['link'],how,'' if r['rc']==0 else '  FAILED rc %d'%r['rc']))
    s=f'{W}/ed-{n}/server.txt'
    if os.path.exists(s): print(open(s).read().rstrip())
