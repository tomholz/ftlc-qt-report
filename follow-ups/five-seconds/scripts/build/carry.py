# carry.py <specs from> <specs to>: copy the object groups' prefix maps from one plan to another (same groups, another main command)
import json,sys
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2])); pm={s['name']:s.get('prefix') for s in a if s['name']!='main'}
for s in b:
    if pm.get(s['name']) and s['lang']=='c++': s['prefix']=pm[s['name']]
json.dump(b,open(sys.argv[2],'w'))
