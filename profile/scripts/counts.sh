#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# counts.sh : one Widgets build per compiler with the counting build
. "$(dirname "$0")/env.sh"; mkdir -p $P/out
CAP=8G TAIL=3000 $SLOT env FTLC_COUNTS=1 python3 $APPRUN $P/bin/fixed.cnt $W6 $P/out/w.fixed.cnt > $P/raw/counts-fixed.txt 2>&1
CAP=8G TAIL=3000 $SLOT env $ALL FTLC_COUNTS=1 python3 $APPRUN $P/bin/levers.cnt $W6 $P/out/w.levers.cnt > $P/raw/counts-levers.txt 2>&1
cmp $P/out/w.fixed $P/out/w.fixed.cnt && cmp $P/out/w.levers $P/out/w.levers.cnt && echo "programs identical to the uninstrumented compilers'"
grep -H COUNT $P/raw/counts-*.txt
