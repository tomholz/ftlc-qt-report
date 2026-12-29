#!/bin/bash
# widgets.sh <round>: the kit's Widgets build for each compiler in turn, capped, one at a time; logs in out/
Q=<qt>; V=$Q/scratch/report/v055/verify; K=$Q/scratch/report/stage/kit; mkdir -p $V/out; r=$1
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
one(){ n=$1 f=$2; shift 2
  for i in $(seq 200); do a=$(free -m | awk '/^Mem/{print $7}'); l=$(cut -d' ' -f1 /proc/loadavg); [ $a -ge 10000 ] && [ ${l%.*} -lt 2 ] && break; sleep 3; done
  { echo "## $n round $r; switches: $*; before: available $a MB, load $l"
    flock $Q/scratch/bc/big.lock env "$@" python3 $K/build_widgets.py --ftlc $f --qtbase $Q/scratch/report/kit/work/fresh/qtbase --work $Q/scratch/report/upd/w055 --name $n-$r \
      --wrap "systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7" 2>&1 | tail -12; } > $V/out/$n.$r.txt 2>&1; }
one rel55 $Q/ftlc-0.5.5/ftlc
one six55 $V/c55/sixfix/build/ftlc
one base55 $V/c55/baseline/build/ftlc
one scan55 $V/c55/scan/build/ftlc
one off55 $V/c55/everything/build/ftlc
one on55 $V/c55/everything/build/ftlc $SW
one rel54 $Q/ftlc-0.5.4/ftlc
one six54 $V/c54/sixfix/build/ftlc
one base54 $V/c54/baseline/build/ftlc
one on54 $V/c54/everything/build/ftlc $SW
echo ROUND $r DONE
