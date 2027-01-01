#!/bin/bash
# wave.sh <1|2>: the untimed checks side by side, in two waves that fit in memory. A watchdog ends our own compilers if less than 1.5 GB are available.
cd "$(dirname "$0")/.."; H=$PWD; t(){ local s=$SECONDS; "${@:2}" > raw/$1.log 2>&1; echo "[$((SECONDS-s)) s] $1 exit $?"; }
(while sleep 1; do a=$(free -m | awk '/^Mem/{print $7}'); [ $a -ge 1500 ] || { echo "WATCHDOG $(date +%T): $a MB available"; pkill -f "^$H/work/[a-z0-9/-]*/build/ftlc"; }; done) & WD=$!; trap 'kill $WD' EXIT
case $1 in
1) t fuzz systemd-run --user --scope -q -p MemoryMax=13G -p MemorySwapMax=0 scripts/checks.sh fuzz & a=$!
   t two-out scripts/two-out.sh & b=$!; (t issues scripts/final.sh issues; t after scripts/after.sh) & c=$!; wait $a $b $c; cp raw/two-out.log raw/two-out.txt;;
2) LOCK=work/lock1 t core-b61 scripts/core.sh b61 & a=$!; LOCK=work/lock2 t core-e61 scripts/core.sh e61 & b=$!; wait $a $b;;
esac; echo "WAVE $1 DONE"
