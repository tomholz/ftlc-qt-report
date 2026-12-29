#!/usr/bin/env python3
# gaps.py <count file>: for a request to the resident snapshot, where the wall time of its job slots goes
# (lines of the pf3 experiment: child ... pid= done_us=, forked pid= at_us= took_us=, reap pid= at_us=, server ...)
import re,sys,statistics as st
ch={}; fk={}; rp={}; srv=None
for l in open(sys.argv[1]):
    q=l.split(); kv=dict(x.split('=') for x in q if re.fullmatch(r'\w+=\d+',x))
    if q[0]=='child': ch[int(kv['pid'])]=(float(q[3]),int(kv['done_us']),float(q[2]),int(kv['sys_us']),int(kv['faults']))
    elif q[0]=='forked': fk[int(kv['pid'])]=(int(kv['at_us']),int(kv['took_us']))
    elif q[0]=='reap': rp[int(kv['pid'])]=int(kv['at_us'])
    elif q[0]=='server': srv=kv
pre=[];post=[];life=[]
for p,(wall,done,cpu,sy,fl) in ch.items():
    if p not in fk or p not in rp: continue
    at,took=fk[p]; start=done-wall*1e6
    pre.append((start-at)/1e3); post.append((rp[p]-done)/1e3); life.append((rp[p]-at)/1e3)
f=lambda v:'sum %.0f ms, median %.1f, max %.1f'%(sum(v),st.median(v),max(v))
print('children',len(pre)); print(' fork call (parent blocked):',f([v[1]/1e3 for v in fk.values()]))
print(' fork call to the child''s clock start:',f(pre)); print(' child clock (compile):','sum %.0f ms'%sum(c[0]*1e3 for c in ch.values()))
print(' child done to reaped by the server:',f(post)); print(' whole life, fork to reap:',f(life)); print(' server:',srv)
