#!/bin/bash
# split.sh: the header edits one group at a time (wn: 7 files, unnamed namespaces; wc: 16 files, include circles), after chain.sh
. <qt>/scratch/report/v050all/scripts/sw.sh
D=<qt>/scratch/report/plugins
while pgrep -f proto/chain.sh >/dev/null; do sleep 3; done
for x in base memo l4; do row $x; for w in wn wc; do env $E $D/proto/run1.sh split-$x-$w.1 $F $D/$w; done; done
