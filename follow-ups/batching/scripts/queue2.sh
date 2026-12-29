#!/bin/bash
# after sweep-t.sh: Widgets trimmed/untrimmed, then real unity files (candidate a) with the unchanged fork
cd "$(dirname "$0")"; B=<qt>/scratch/forkbuild; until grep -q "SWEEP DONE" ../raw/sweep-t1.log 2>/dev/null; do sleep 5; done
./sweep-wt.sh WT "1 2" - n32 l4 > ../raw/sweep-wt1.log 2>&1
for n in 8 4; do CMDW=$B/batch/un/t$n.cmd.json python3 w.py unity$n $B/agent/fk4/build/ftlc - 24 -ferror-limit=0; done > ../raw/unity.log 2>&1; echo UNITY DONE >> ../raw/unity.log
