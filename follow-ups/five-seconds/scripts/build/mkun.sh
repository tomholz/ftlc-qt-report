#!/bin/bash
# mkun.sh <n> <prefix dir>: command file un<n>.json with Qt's sources in unity files of n, and map-un<n>.json (unity files -> module prefix, the rest as in <prefix dir>/map.json)
W=<qt>/scratch/forkbuild/quest5; n=$1; P=$2; mkdir -p $W/un; SRC=${SRC:-<qt>/scratch/forkbuild/agent/app-cmd-O3.json}; T=${T:-un}
python3 $W/bin/unity-app.py $n $SRC $W/un/$T$n "${@:3}"
python3 - <<PY
import json,os
P='$P'; m=json.load(open(P+'/map.json')); rows=[[r'/unity_%s_\d+_$n\.cpp\$'%k,P+'/prefix-%s.h'%h] for k,h in (('corelib','corelib'),('gui','gui'),('widgets','widgets'),('network','network'),('sql','sql'),('plugins','tls')) if os.path.exists(P+'/prefix-%s.h'%h)]
json.dump(rows+m,open(P+'/map-$T$n.json','w')); print(len(rows),'unity rows +',len(m))
PY
