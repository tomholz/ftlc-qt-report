#!/bin/bash
# heavy2.sh: after the last change to the "everything" patch: its Widgets builds and the tests with switches on
Q=<qt>; V=$Q/scratch/report/v055/fix119; . $V/../scripts/sw.sh; X=$V/bin/ftlc-everything; W=$Q/scratch/report/upd/w055
source <(sed -n '/^S=\|^one()/,/^  python3/p;/^t()/p' $V/scripts/heavy-noload.sh | sed 's/^Q=.*//'); S=$Q/scratch; H=$S/report/v055; t on7 $X 18000 $SW; echo HEAVY2 DONE
