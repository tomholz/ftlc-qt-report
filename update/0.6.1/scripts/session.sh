#!/bin/bash
# session.sh: every timed row, two rounds, one build at a time, beside 0.5.11; the second round runs in the opposite order.
# Rows: released, baseline (b), everything on (e), and with the optional Qt patch of the kit: qpb61 (baseline), qpe61 (everything on)
cd "$(dirname "$0")/.."; H=$PWD; . scripts/sw.sh; QE=$H/../qtedits; S=$H/../..; mkdir -p raw/app raw/kit
(while sleep 1; do a=$(free -m | awk '/^Mem/{print $7}'); [ $a -ge 1000 ] || { echo "WATCHDOG $(date +%T): $a MB available, ending our compiler"; pkill -f "^$H/work/[a-z]*/build/ftlc"; }; done) & WD=$!; trap 'kill $WD' EXIT
idle(){ for i in $(seq 20); do l=$(cut -d' ' -f1 /proc/loadavg); [ ${l%.*} -lt 2 ] && break; sleep 3; done; echo "$(date +%T) load $l, $(free -m | awk '/^Mem/{print $7}') MB available"; }
rev(){ [ $r = 1 ] && echo "$@" || echo "$@" | tr ' ' '\n' | tac; }
qrow(){ case $1 in qpb61) row b61;; qpe61) row e61;; esac; }
python3 ../stage/kit/build_widgets.py --ftlc <qt>/ftlc-0.6.1/ftlc --qtbase ../kit/work/fresh/qtbase --work work/wkq --qt-fewer-rereads --prepare-only | tail -1
for r in 1 2; do for n in $(rev rel61 b511 b61 e511 e61 qpb61 qpe61); do idle
  case $n in qp*) qrow $n; echo "## $n.$r"; flock $S/bc/big.lock env X=1 $E python3 ../stage/kit/build_widgets.py --ftlc $F --qtbase ../kit/work/fresh/qtbase --work work/wkq --name $n.$r --qt-fewer-rereads --wrap "systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7" > raw/kit/$n.$r.txt 2>&1; grep -E 'exit code|prints|killed' raw/kit/$n.$r.txt;;
  *) scripts/wr.sh $r $n;; esac; done; done; echo WIDGETS DONE
for r in 1 2; do for n in $(rev e511 e61 qpe61 b511 b61 qpb61); do idle
  case $n in qp*) qrow $n; o=raw/app/$n.$r.txt; echo "row $n; switches: $E" > $o
    flock $S/bc/big.lock $QE/ns.sh env CAP=16000M PIN=0-23 J=12 STAT=1 TAIL=200000 $E python3 $S/bc/integrate/apprun.py $F $QE/work/app.json $H/work/out/app-$n.$r >> $o 2>&1; echo "after: load $(cut -d' ' -f1 /proc/loadavg)" >> $o; python3 scripts/sum.py $o;;
  *) scripts/run.sh app $r $n;; esac; done; done; echo APP DONE
