#!/bin/bash
# light.sh: all issue examples, first-version baseline against the corrected baseline; then the 19 QtCore tests against GCC with the corrected baseline
Q=<qt>; V=$Q/scratch/report/v055/fix119v; H=$Q/scratch/report/v055
python3 $Q/ftlc-shim/tools/check_issues.py $H/verify/c55/baseline/build/ftlc $V/k3/baseline/build/ftlc 2>&1 | sed "s#$Q#<qt>#g" > $V/out/issues-first-corrected.txt; echo "issues: same $(grep -c 'same' $V/out/issues-first-corrected.txt), changed $(grep -c 'CHANGED' $V/out/issues-first-corrected.txt)"
cp $V/k3/baseline/build/ftlc $V/ftlc-k3base.core; echo "# corrected baseline, kit build" >> $V/ftlc-k3base.core
FTLC=$V/ftlc-k3base.core flock $Q/scratch/bc/big.lock bash $Q/ftlc-shim/tests/core19.sh $V/core19 2>&1 | sed "s#$Q#<qt>#g" > $V/out/core19.txt; echo "core19: SAME $(grep -c '^SAME\|SAME' $V/out/core19.txt), DIFF $(grep -c 'DIFF' $V/out/core19.txt)"
