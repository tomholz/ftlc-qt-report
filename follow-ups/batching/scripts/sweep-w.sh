#!/bin/bash
# sweep-w.sh <label> <jobs> <runs> <modes...>: clean Widgets builds; mode "-" = the published unbatched compiler (fk4), others = the batching compiler
cd "$(dirname "$0")"; B=<qt>/scratch/forkbuild; l=$1 j=$2 r=$3; shift 3
for i in $(seq $r); do for m in "$@"; do F=$B/batch/tc/build/ftlc; [ $m = - ] && F=$B/agent/fk4/build/ftlc; NEED=10000 python3 w.py $l$m-j$j.$i $F $m $j; done; done
