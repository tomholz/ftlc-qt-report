#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# record.sh <fixed|levers> <n> : samples one Widgets build (cpu-clock, user space, 997 Hz, frame pointers)
. "$(dirname "$0")/env.sh"; mkdir -p $P/out; k=$1; n=$2
[ $k = levers ] && E="$ALL" || E=""
uptime > $P/raw/perf-$k-$n.txt
CAP=8G $SLOT env $E python3 $APPRUN $P/bin/$k.sym $W6 $P/out/w.$k.perf $P/out/$k-$n.data >> $P/raw/perf-$k-$n.txt 2>&1
grep "lex +\|parse +\|WALL" $P/raw/perf-$k-$n.txt
$PERF script -i $P/out/$k-$n.data -F tid,time,ip > $P/out/$k-$n.raw 2>/dev/null
wc -l $P/out/$k-$n.raw
