#!/bin/bash
# heavy.sh: Widgets with the four new compilers, the application's tests, the QtCore tests; after verify/heavy.sh and scripts/core.sh of v055
Q=<qt>; S=$Q/scratch; H=$S/report/v055; V=$H/fix119; mkdir -p $V/app $V/appout $V/raw/app
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
$V/scripts/w.sh fin119-five $V/bin/ftlc-five; $V/scripts/w.sh fin119-base $V/bin/ftlc-baseline; $V/scripts/w.sh fin119-on $V/bin/ftlc-everything $SW; $V/scripts/w.sh fin119-off $V/bin/ftlc-everything
cmp $S/report/upd/w055/widgets-fin119-base $S/report/upd/w055/widgets-fin119-off && echo "Widgets program: everything (switches off) byte-identical to the baseline's"
echo WIDGETS DONE
one(){ w=$1 n=$2 f=$3 need=$4; shift 4; C=$S/bc/orch/tests-nossl.json; o=$V/raw/app/$w-$n.txt; ok=0
  for i in $(seq 200); do a=$(free -m | awk '/^Mem/{print $7}'); l=$(cut -d' ' -f1 /proc/loadavg); [ $a -ge $need ] && ok=1 && break; sleep 3; done
  [ $ok = 1 ] || { echo "$w $n: not run: memory or load: available $a MB, needed $need, load $l" | tee $o; return 1; }
  { echo "$w $n; switches: $*"; echo "started $(date '+%F %T'); before: available $a MB, load $l"; } >$o
  flock $S/bc/big.lock timeout 900 env CAP=19500M PIN=0-23 J=12 STAT=1 TAIL=200000 "$@" python3 $S/bc/integrate/apprun.py $f $C $V/appout/final-$w-$n 2>&1 | grep -avE '^\s*$' >>$o
  python3 $H/scripts/sum.py $o; }
t(){ n=$1; one tests "$@" && [ -x $V/appout/final-tests-$n ] && python3 $S/run2/tests.py $V/appout/final-tests-$n $V/app/final-tests-$n 2>&1 | sed "s#$Q#<qt>#g" >$V/raw/app/tests-$n.result.txt; echo "tests $n: $(head -3 $V/raw/app/tests-$n.result.txt | tr '\n' ' ')"; }
t baseline $V/bin/ftlc-baseline 18000; t on $V/bin/ftlc-everything 18000 $SW
echo TESTS DONE
cp $V/bin/ftlc-baseline $V/bin/ftlc.core; echo "fix119 baseline" >>$V/bin/ftlc.core
FTLC=$V/bin/ftlc.core flock $S/bc/big.lock bash $Q/ftlc-shim/tests/core19.sh $V/work/core-final >$V/raw/core19.txt 2>&1; echo "core19: $(grep -c ^SAME $V/raw/core19.txt) SAME, $(grep -c ^DIFF $V/raw/core19.txt) DIFF"
echo HEAVY DONE
