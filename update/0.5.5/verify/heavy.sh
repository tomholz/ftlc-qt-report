#!/bin/bash
# heavy.sh: after the Widgets rounds: whole-application builds and the application's tests, one at a time, capped at 19,500 MB, never with network
Q=<qt>; S=$Q/scratch; V=$S/report/v055/verify; H=$S/report/v055; mkdir -p $V/app $V/appout
while pgrep -f 'verify/widgets.sh|/widgets.sh [12]' >/dev/null; do sleep 5; done
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
one(){ w=$1 n=$2 f=$3 need=$4; shift 4; case $w in app) C=$S/app-cmd.json;; tests) C=$S/bc/orch/tests-nossl.json;; esac; o=$V/app/$w-$n.txt; ok=0
  for i in $(seq 200); do a=$(free -m | awk '/^Mem/{print $7}'); l=$(cut -d' ' -f1 /proc/loadavg); [ $a -ge $need ] && [ ${l%.*} -lt 3 ] && ok=1 && break; sleep 3; done
  [ $ok = 1 ] || { echo "$w $n: not run: memory or load: available $a MB, needed $need, load $l" | tee $o; return 1; }
  { echo "$w $n; switches: $*"; echo "started $(date '+%F %T'); before: available $a MB, load $l"; } >$o
  flock $S/bc/big.lock timeout 900 env CAP=19500M PIN=0-23 J=12 STAT=1 TAIL=200000 "$@" python3 $S/bc/integrate/apprun.py $f $C $V/appout/$w-$n 2>&1 | grep -avE '^\s*$' >>$o
  python3 $H/scripts/sum.py $o; }
one app on55 $V/c55/everything/build/ftlc 12500 $SW && cmp $V/appout/app-on55 $H/work/out/app-e55.1 && echo "app on55: byte-identical to the agent's"
one app scan55 $V/c55/scan/build/ftlc 18000
for n in noeb baseline; do one tests $n $V/c55/$n/build/ftlc 18000 && [ -x $V/appout/tests-$n ] && python3 $S/run2/tests.py $V/appout/tests-$n $V/tests-$n 2>&1 | sed "s#$Q#<qt>#g" >$V/app/tests-$n.result.txt; echo "tests $n: $(head -3 $V/app/tests-$n.result.txt | tr '\n' ' ')"; done
echo HEAVY DONE
