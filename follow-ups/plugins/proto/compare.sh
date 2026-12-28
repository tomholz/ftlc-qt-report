#!/bin/bash
# compare.sh: plain kit sources (w) and the header edits (wq) in turn, with the 0.5.0 baseline, the header memo alone, and everything on
. <qt>/scratch/report/v050all/scripts/sw.sh
D=<qt>/scratch/report/plugins
for r in 1 2; do for x in base memo l4; do row $x; for w in w wq; do env $E $D/proto/run1.sh cmp-$x-$w.$r $F $D/$w; done; done; done
