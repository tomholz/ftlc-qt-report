#!/usr/bin/env python3
# objnorm.py <pairs.json from srccmp.py>: compare the fork's native objects (FTLC-X02) up to the order of their symbols:
# every symbol as (name, flags, alignment, bytes, its edges as (offset, target, addend)); an unnamed target stands as a hash of its content.
import struct,sys,json,hashlib,collections
def load(p):
    x=open(p,'rb').read(); ns,ne,nst,sa=struct.unpack_from('<IIII',x,8); off=32+nst*8
    S=[struct.unpack_from('<8I',x,off+i*32) for i in range(ns)]; eo=off+ns*32; E=[struct.unpack_from('<IIq',x,eo+i*16) for i in range(ne)]; base=eo+ne*16
    name=lambda s: x[base+s[2]:base+s[2]+s[3]]
    data=lambda s: x[base+s[4]:base+s[4]+s[5]] if not s[0]&(64|128) else b''
    memo={}
    rel=lambda s,at: at-s[4] if s[4]<=at<s[4]+max(s[5],1) else at
    def key(i,depth=0):
        if i>=len(S): return b'?%d'%i
        s=S[i]; n=name(s)
        if n: return n
        if (i,depth) in memo: return memo[(i,depth)]
        h=hashlib.md5(bytes([s[0]&255])+data(s))
        if depth<3:
            for e in E[s[6]:s[6]+s[7]]: h.update(struct.pack('<IIq',rel(s,e[0]),e[1]>>24,e[2])+key(e[1]&0xffffff,depth+1))
        memo[(i,depth)]=b'#'+h.digest(); return memo[(i,depth)]
    out=collections.Counter()
    for i,s in enumerate(S):
        ed=tuple((rel(s,e[0]),e[1]>>24,key(e[1]&0xffffff),e[2]) for e in E[s[6]:s[6]+s[7]])
        out[(key(i),s[0],s[1],hashlib.md5(data(s)).digest(),ed)]+=1
    return out,x[32:32+nst*8]
D=json.load(open(sys.argv[1])); same=0; bad=[]
for x,a,b in D:
    A,ha=load(a); B,hb=load(b)
    if A==B: same+=1
    else: bad.append((x,len(A-B),len(B-A)))
print(len(D),'pairs:',same,'equal up to symbol order,',len(bad),'not')
for x,u,v in bad[:15]: print('  ',x.replace('<qt>/',''),u,v)
json.dump(bad,open(sys.argv[1]+'.bad','w'))
