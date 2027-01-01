#!/usr/bin/env python3
# objstat.py <dir>...: code bytes in the fork's native objects (FTLC-X02): all definitions, weak (inline) definitions, and bytes left when each external name is kept once
import struct,sys,glob,collections
tot=loc=0; by=collections.defaultdict(list); nobj=0; weak=0
for d in sys.argv[1:]:
    for p in glob.glob(d+'/*.o'):
        x=open(p,'rb').read()
        if x[:8]!=b'FTLC-X02': continue
        nobj+=1; ns,ne,nst,sa=struct.unpack_from('<IIII',x,8); off=32+nst*8; base=off+ns*32+ne*16
        for i in range(ns):
            fl,al,nm,ln,da,sz,fi,co=struct.unpack_from('<8I',x,off+i*32)
            if not fl&1 or fl&(64|128) or not sz: continue
            tot+=sz
            if fl&16: by[x[base+nm:base+nm+ln]].append(sz); weak+=sz if fl&32 else 0
            else: loc+=sz
uniq=sum(max(v) for v in by.values()); dup=sum(sum(v)-max(v) for v in by.values())
print(f'{nobj} objects: code {tot/1e6:.1f} MB = file-local {loc/1e6:.1f} + external {sum(map(sum,by.values()))/1e6:.1f} (weak {weak/1e6:.1f}); external names {len(by)}, kept once {uniq/1e6:.1f} MB, duplicates {dup/1e6:.1f} MB ({100*dup/tot:.0f}% of all code)')
top=sorted(by.items(),key=lambda kv:-(sum(kv[1])-max(kv[1])))[:8]
for k,v in top: print('   %6.0f KB in %4d copies  %s'%((sum(v)-max(v))/1e3,len(v),k[:90].decode('latin1')))
