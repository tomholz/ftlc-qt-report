#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# record_app.sh <fixed|levers> [cap]: one sampled whole-application build under both locks; never runs the program it builds
. "$(dirname "$0")/env.sh"; k=$1; cap=${2:-19500M}; [ $k = levers ] && E="$ALL" || E=""; L=$P/out/app-$k.log
export APPRUN PERF P k E cap L; export CMD=$S/app-cmd.json
while :; do
  flock $S/bc/big2.lock flock $S/bc/big.lock bash -c '
    a=$(free -m | awk "/^Mem/{print \$7}"); [ $a -ge 20480 ] || { echo "$(date +%T) only $a MB available, waiting"; exit 75; }
    { uptime; free -m; } > $L
    timeout 900 env $E CAP=$cap PIN=0-23 J=12 TAIL=400000 FTLC_TAGSTAT=1 python3 $APPRUN $P/bin/$k.apptag $CMD $P/out/app-$k.bin $P/out/app-$k.data >> $L 2>&1; { uptime; free -m; } >> $L; exit 0'
  [ $? = 75 ] || break; sleep 20
done
# published log: only times, memory and counts, no names from the application
grep -a "^rc\|load av\|^Mem:\|^MEM\|^AT \|^TAG \|lex +\|parse +\|lower to\|optimize +\|write ob\|  total\|WALL\|parallel loops" $L > $P/raw/app-$k.txt
$PERF script -i $P/out/app-$k.data -F tid,time,ip > $P/out/app-$k.raw 2>/dev/null
python3 $P/scripts/agg.py $P/bin/$k.apptag $P/out/app-$k.raw $P/out/app-$k.pkl $P/app-$k
