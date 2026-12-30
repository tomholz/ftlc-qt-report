#!/bin/bash
# after.sh: the follow-up runs after the timed session, one after the other (raw/after.log)
cd "$(dirname "$0")/.."; H=$PWD; S=<tmp> export FTLC_NOCACHE=1
echo "#### two-out"; scripts/two-out.sh > raw/two-out.txt 2>&1; cat raw/two-out.txt
echo "#### kit check"; rm -rf $S/kc; bash ../stage/kit/build_compilers.sh $H/work/clean <qt>/ftlc-0.5.7/ftlc $S/kc sixfix baseline everything 2>&1 | tail -3
for p in "sixfix six" "baseline baseline" "everything everything"; do set -- $p; cmp $S/kc/$1/build/ftlc work/$2/build/ftlc && echo "kit $1 = measured $2"; done; rm -rf $S/kc
echo "#### examples"; scripts/chk_regs.sh > raw/regs-0.5.7.txt 2>&1; cat raw/regs-0.5.7.txt
echo "#### 1661"; bash ../stage/update/0.5.6/regressions/vector-iterator-compare-quadratic/time.sh <qt>/ftlc-0.5.5/ftlc <qt>/ftlc-0.5.6/ftlc <qt>/ftlc-0.5.7/ftlc 2>&1 | tee raw/1661-0.5.7.txt
