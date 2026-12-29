# mkedits.py: edited copies of four application files (as in the fork's measurements: one added function, two versions each)
import os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=H+'/app/src/src/'; D=H+'/work/edits'; os.makedirs(D,exist_ok=True)
for f in ('ui/fieldvalidity.cpp','ui/mainwindow.cpp','util/json_readers.cpp','poe/types/item.h'):
    s=open(S+f).read(); b=os.path.basename(f).replace('.','_')
    for k in (1,2):
        t=f'inline int edited_{b}_{k}() {{ return {k}; }}\n' if f.endswith('.h') else f'int edited_{b}_{k}() {{ return {k}; }}\n'
        i=s.rfind('#endif') if f.endswith('.h') and '#pragma once' not in s else len(s)
        open(f'{D}/{b}.{k}','w').write(s[:i]+'\n'+t+s[i:])
