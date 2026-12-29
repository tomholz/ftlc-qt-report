#!/bin/bash
# sweep-a.sh <label> <jobs> <run numbers> <modes...>: clean application builds, objects included. "-" = published unbatched compiler (fk4); l4 = our one command
cd "$(dirname "$0")"; B=<qt>/scratch/forkbuild; l=$1 j=$2 r=$3; shift 3; export WEIGHTS=$B/batch/app/u1.phases
for i in $r; do for m in "$@"; do
 if [ $m = l4 ]; then ./one.sh $l-l4.$i; continue; fi
 F=$B/batch/tc/build/ftlc; [ $m = - ] && F=$B/agent/fk4/build/ftlc; [[ $m = *b ]] && { WEIGHTS= python3 a.py $l$m-j$j.$i $F ${m%b} $j; continue; }
 python3 a.py $l$m-j$j.$i $F $m $j; done; done; echo SWEEP DONE
