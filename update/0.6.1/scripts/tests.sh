#!/bin/bash
# tests.sh: the application's 189 test programs for four rows, then the start check. Builds are untimed here: the two smaller ones run together,
# then the two baseline ones one by one while finished programs run their tests. A watchdog ends our compilers below 1.2 GB of available memory.
cd "$(dirname "$0")/.."; H=$PWD; . scripts/sw.sh; QE=$H/../qtedits; S=$H/../..; mkdir -p raw/tests work/out
(while sleep 1; do a=$(free -m | awk '/^Mem/{print $7}'); [ $a -ge 1200 ] || { echo "WATCHDOG $(date +%T): $a MB available, ending our compiler"; pkill -f "^$H/work/[a-z]*/build/ftlc"; }; done) & WD=$!; trap 'kill $WD' EXIT
b(){ local o=raw/tests/$1.1.txt; row $2; echo "row $1; switches: $E" > $o
  $4 env CAP=$3M PIN=0-23 J=12 STAT=1 TAIL=200000 $E python3 $S/bc/integrate/apprun.py $F $5 $H/work/out/tests-$1.1 >> $o 2>&1; [ -x work/out/tests-$1.1 ] || echo "$1: no program"; }
t(){ python3 $S/run2/tests.py $H/work/out/tests-$1.1 $H/work/tests-$1 2>&1 | sed "s#<qt>#<qt>#g" > raw/tests/$1.result.txt; echo "$1: $(head -1 raw/tests/$1.result.txt)"; }
P=$S/bc/orch/tests-nossl.json X=$QE/work/tests.json
b e61 e61 12000 "" $P & x=$!; b qpe61 e61 10000 $QE/ns.sh $X & y=$!; wait $x $y
(t e61; t qpe61) & z=$!
b b61 b61 16000 "" $P; t b61 & w=$!; b qpb61 b61 16000 $QE/ns.sh $X; t qpb61; wait $z $w
ROUND=1 scripts/start.sh b61 e61 qpb61 qpe61 > raw/start.log 2>&1
for n in b61 e61 qpb61 qpe61; do grep "^$n: iso" raw/start.log; cmp work/start/$n/shot/shot.png ../v0511/work/start/e511/shot/shot.png && echo "$n: same picture as 0.5.11"; done; echo TESTS DONE
