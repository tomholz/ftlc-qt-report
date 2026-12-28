#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# record_tag.sh <fixed|levers> <n> : as record.sh, with the marked compiler; EV and extra environment pass through
. "$(dirname "$0")/env.sh"; mkdir -p $P/out; k=$1; n=$2
[ $k = levers ] && E="$ALL" || E=""
uptime > $P/raw/tag-$k-$n.txt
CAP=8G TAIL=100000 $SLOT env $E FTLC_TAGSTAT=1 python3 $APPRUN $P/bin/$k.tag $W6 $P/out/w.$k.tag $P/out/tag-$k-$n.data >> $P/raw/tag-$k-$n.txt 2>&1
grep "lex +\|parse +\|WALL" $P/raw/tag-$k-$n.txt
$PERF script -i $P/out/tag-$k-$n.data -F tid,time,ip > $P/out/tag-$k-$n.raw 2>/dev/null
python3 $P/scripts/agg.py $P/bin/$k.tag $P/out/tag-$k-$n.raw $P/out/tag-$k-$n.pkl $P/tag-$k
