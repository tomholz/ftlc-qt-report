# objdiff.py <a.o> <b.o>: compare two of the fork's native objects (format FTLC-X02: header, symbols, edges, bytes)
import struct,sys
def load(p):
    x=open(p,'rb').read(); ns,ne,nst,sa=struct.unpack_from('<IIII',x,8); off=32+nst*8
    S=[struct.unpack_from('<8I',x,off+i*32) for i in range(ns)]; eo=off+ns*32; E=[struct.unpack_from('<IIq',x,eo+i*16) for i in range(ne)]; base=eo+ne*16
    return x,S,E,base
a,Sa,Ea,ba=load(sys.argv[1]); b,Sb,Eb,bb=load(sys.argv[2])
print('size',len(a),len(b),'symbols',len(Sa),len(Sb),'edges',len(Ea),len(Eb),'bytes',len(a)-ba,len(b)-bb)
nm=lambda x,base,s: x[base+s[2]:base+s[2]+s[3]].decode('latin1')
na=[nm(a,ba,s) for s in Sa]; nb=[nm(b,bb,s) for s in Sb]
sa=set(na); sb=set(nb); print('names only in a',len(sa-sb),'only in b',len(sb-sa))
for x in sorted(sa-sb)[:6]: print('  a:',x[:300])
for x in sorted(sb-sa)[:6]: print('  b:',x[:300])
d=[i for i in range(min(len(na),len(nb))) if na[i]!=nb[i] or Sa[i][0]!=Sb[i][0] or Sa[i][5]!=Sb[i][5]]
print('symbol positions that differ (name, flags or size):',len(d))
for i in d[:6]: print('  ',i,Sa[i][0],Sa[i][5],na[i][:120],'|',Sb[i][0],Sb[i][5],nb[i][:120])
df=[i for i in range(min(len(a),len(b))) if a[i]!=b[i]]
print('bytes that differ',len(df), 'first',df[:12])
so=32+struct.unpack_from('<I',a,16)[0]*8
for i in df[:12]:
    if i<so: print('  header',i)
    elif i<so+len(Sa)*32: k=(i-so)//32; print('  symbol record',k,'field',(i-so)%32//4,Sa[k],Sb[k],na[k][:100])
    elif i<ba: k=(i-so-len(Sa)*32)//16; print('  edge',k,Ea[k],Eb[k])
    else:
        o=i-ba; own=[k for k,s in enumerate(Sa) if s[5] and s[4]<=o<s[4]+s[5]] + [k for k,s in enumerate(Sa) if s[2]<=o<s[2]+s[3]]
        print('  bytes at',o,'code' if o<Sa[0][4] else '', [(k,na[k][:100],Sa[k][0]) for k in own[:2]], a[i-8:i+24], b[i-8:i+24])
