#!/bin/bash
# sweep-wt.sh <label> <runs> <modes>: Widgets, untrimmed and trimmed in turn (separate objects made before, not timed); - = unbatched fk4, l4 = one command
cd "$(dirname "$0")"; B=<qt>/scratch/forkbuild; l=$1 r=$2; shift 2; K=$B/batch/kw4
for i in $r; do for m in "$@"; do
 if [ $m = l4 ]; then python3 w1.py $l-l4-full.$i $B/agent/w/widgets-l4-a.cmd.json; WORK=$K/w python3 w1.py $l-l4-trim.$i $K/one.cmd.json; continue; fi
 F=$B/batch/tc/build/ftlc; [ $m = - ] && F=$B/agent/fk4/build/ftlc
 python3 w.py $l$m-full.$i $F $m 24; WORK=$K/w CMDW=$K/sep.cmd.json python3 w.py $l$m-trim.$i $F $m 24; done; done; echo SWEEP DONE
