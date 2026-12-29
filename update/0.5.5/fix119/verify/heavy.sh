#!/bin/bash
# heavy.sh: checks of the corrected compilers as built by the kit (k3/): generated programs without a C file and with the switches on, Widgets, the application's tests, the whole application.
# Capped, one at a time under the lock, never with network. Another session was using the machine at the same time: times are not from a quiet machine.
Q=<qt>; S=$Q/scratch; V=$S/report/v055/fix119v; K=$S/report/stage/kit; H=$S/report/v055; G=$H/fix119/scripts/fuzz_overload_files.py; mkdir -p $V/out $V/app $V/appout $V/fz
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
idle(){ for i in $(seq 100); do a=$(free -m | awk '/^Mem/{print $7}'); l=$(cut -d' ' -f1 /proc/loadavg); [ $a -ge $1 ] && [ ${l%.*} -lt 3 ] && return 0; sleep 3; done; [ $a -ge $1 ]; }
fz(){ o=$1 n=$2 s=$3; shift 3; flock $S/bc/big.lock systemd-run --user --scope -q -p MemoryMax=10G -p MemorySwapMax=0 env FZ=--kinds "${EXTRA[@]}" python3 $G $n $s $V/fz/$o "$@" 2>&1 | cut -c1-240 | sed "s#$Q#<qt>#g" >$V/out/gen-$o.txt; grep -aE "valid programs|wrong [0-9]" $V/out/gen-$o.txt; }
w(){ n=$1 f=$2; shift 2; idle 10000
  { echo "## $n; switches: $*; before: available $a MB, load $l"
    flock $S/bc/big.lock env "$@" python3 $K/build_widgets.py --ftlc $f --qtbase $S/report/kit/work/fresh/qtbase --work $S/report/upd/w055 --name $n \
      --wrap "systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7" 2>&1 | tail -12; } > $V/out/$n.txt 2>&1; }
one(){ w=$1 n=$2 f=$3 need=$4; shift 4; case $w in app) C=$S/app-cmd.json;; tests) C=$S/bc/orch/tests-nossl.json;; esac; o=$V/app/$w-$n.txt
  idle $need || { echo "$w $n: not run: memory: available $a MB, needed $need, load $l" | tee $o; return 1; }
  { echo "$w $n; switches: $*"; echo "started $(date '+%F %T'); before: available $a MB, load $l"; } >$o
  flock $S/bc/big.lock timeout 900 env CAP=19500M PIN=0-23 J=12 STAT=1 TAIL=200000 "$@" python3 $S/bc/integrate/apprun.py $f $C $V/appout/$w-$n 2>&1 | grep -avE '^\s*$' >>$o
  python3 $H/scripts/sum.py $o; }
EXTRA=(NOC=1); fz seed3-noC 10000 3 "rel $Q/ftlc-0.5.5/ftlc" "oldbase $H/verify/c55/baseline/build/ftlc" "five $V/k3/sixfix/build/ftlc" "base $V/k3/baseline/build/ftlc"
EXTRA=(); fz seed1-on 1500 1 "rel $Q/ftlc-0.5.5/ftlc" "oldon $H/verify/c55/everything/build/ftlc $SW" "on $V/k3/everything/build/ftlc $SW"
echo GEN DONE
for r in 1; do
w h-six-$r $V/k3/sixfix/build/ftlc
w h-base-$r $V/k3/baseline/build/ftlc
w h-scan-$r $V/k3/scanfix/build/ftlc
w h-off-$r $V/k3/everything/build/ftlc
w h-on-$r $V/k3/everything/build/ftlc $SW
done
echo WIDGETS DONE
one tests on3 $V/k3/everything/build/ftlc 12500 $SW && python3 $S/run2/tests.py $V/appout/tests-on3 $V/tests-on3 2>&1 | sed "s#$Q#<qt>#g" >$V/app/tests-on3.result.txt; echo "tests on: $(head -3 $V/app/tests-on3.result.txt | tr '\n' ' ')"
one tests base3 $V/k3/baseline/build/ftlc 18000 && python3 $S/run2/tests.py $V/appout/tests-base3 $V/tests-base3 2>&1 | sed "s#$Q#<qt>#g" >$V/app/tests-base3.result.txt; echo "tests base: $(head -3 $V/app/tests-base3.result.txt | tr '\n' ' ')"
one app on3 $V/k3/everything/build/ftlc 12500 $SW
echo HEAVY DONE
