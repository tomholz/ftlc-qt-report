#!/bin/bash
# ab.sh: Widgets build time, old and new baseline and five alternating, nothing else running
V=<qt>/scratch/report/v055; F=$V/fix119
for r in 1 2; do for p in "oldbase $V/verify/c55/baseline/build/ftlc" "newbase $F/bin/ftlc-baseline" "oldfive $V/verify/c55/sixfix/build/ftlc" "newfive $F/bin/ftlc-five"; do set -- $p; $F/scripts/w.sh ab$r-$1 $2 | grep "==\|exit code [0-9]*, "; done; done
echo AB DONE
