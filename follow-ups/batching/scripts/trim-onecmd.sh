#!/bin/bash
# trim-onecmd.sh <command prefix> <trimmed Qt folder> <out dir> [suffix: -tests]: source-carrying objects for the files whose headers changed, and the command file for our one-command compiler
cd "$(dirname "$0")"; P=$1 D=$2 O=$3; F=../../v050all/work/n/pack/build/ftlc; F=$(realpath $F)
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 env FTLC_NOCACHE=1 MODE="--color=never" ONLY="$D/" QTB=$D OBJECTS=${P}objects.json python3 app_objects.py $F $O 8
python3 - $P $O <<'P'
import json,sys
P,O=sys.argv[1:3]; c=json.load(open(P+'app-cmd-O3.json')); l=open(O+'/list').read().split('\n'); k=0; new=[]
for x in c['cmd']:
    if x.endswith('.o'): new.append(l[k] if l[k] not in('old','') else x); k+=1
    else: new.append(x)
c['cmd']=new; json.dump(c,open(P+'one-cmd.json','w')); print(k,'objects,',sum(x!='old' for x in l),'rebuilt')
P
