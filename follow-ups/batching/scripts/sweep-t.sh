#!/bin/bash
# sweep-t.sh <label> <runs> <modes...>: untrimmed and trimmed application builds in turn; "-" = unbatched fk4, l4 = one command; a mode with suffix o also compiles the C++ objects in groups of 8 (compiler td)
cd "$(dirname "$0")"; B=<qt>/scratch/forkbuild; l=$1 r=$2; shift 2
for i in $r; do for m in "$@"; do
 if [ $m = l4 ]; then ./one.sh $l-l4-full.$i; CMD=$B/batch/qt/t4-one-cmd.json ./one.sh $l-l4-trim.$i; continue; fi
 F=$B/batch/tc/build/ftlc; [ $m = - ] && F=$B/agent/fk4/build/ftlc; g=${m%o}; [ $g != $m ] && { F=$B/batch/td/build/ftlc; export GROUP=8; } || unset GROUP
 WEIGHTS=$B/batch/app/u1.phases python3 a.py $l$m-full.$i $F $g 24; ./try-trim.sh $l$m-trim.$i $B/batch/qt/t4- $B/batch/qt/trim4 $g 24 $F; done; done; echo SWEEP DONE
