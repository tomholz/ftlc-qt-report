#!/usr/bin/env python3
# objcmp.py <build dir a> <build dir b>: are the objects and the programs of two orchestrated builds byte-identical?
import os,glob,sys
a,b=sys.argv[1:3]; same=diff=miss=0; D=[]
for p in glob.glob(a+'/*.ftlc/*.o')+glob.glob(a+'/*.o'):
    q=b+p[len(a):]
    if not os.path.exists(q): miss+=1; continue
    if open(p,'rb').read()==open(q,'rb').read(): same+=1
    else: diff+=1; D.append(p[len(a):])
print('objects: same',same,'different',diff,'missing',miss,D[:4])
if os.path.exists(a+'/app') and os.path.exists(b+'/app'): print('programs identical:', open(a+'/app','rb').read()==open(b+'/app','rb').read())
