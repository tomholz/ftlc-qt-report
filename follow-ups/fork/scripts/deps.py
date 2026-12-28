# deps.py <run name> <widgets|app>: from a run with DEPS=1, which source reads which header -> raw/deps-<w>.json {header: [sources]}; prints the most used ones
import json,sys,os,collections
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n,w=sys.argv[1:3]
D=collections.defaultdict(list)
for r in json.load(open(f'{H}/raw/{n}.json'))['res']:
    p=f'{H}/work/{n}/{r["i"]}.d'
    if not os.path.exists(p): continue
    for h in set(open(p).read().split(':',1)[1].replace('\\\n',' ').split()): D[os.path.realpath(os.path.join('<qt>/build-ftlc24',h))].append(r['first'])
json.dump(D,open(f'{H}/raw/deps-{w}.json','w'))
for h,s in sorted(D.items(),key=lambda x:-len(x[1])):
    if '/app/src/' in h and h.endswith('.h') or h.endswith(('/qstring.h','/qwidget.h','/qobject.h')): print(len(s),h)
