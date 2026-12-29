#!/bin/bash
# gen2.sh: generated programs with the corrected compilers as built by the kit (k3/): without a C file (seed 3), with a C file (seed 5), and with the switches on (seed 1). Under the lock, capped at 10 GB.
Q=<qt>; S=$Q/scratch; V=$S/report/v055/fix119v; H=$S/report/v055; G=$H/fix119/scripts/fuzz_overload_files.py
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
fz(){ o=$1 n=$2 s=$3; shift 3; flock $S/bc/big.lock systemd-run --user --scope -q -p MemoryMax=10G -p MemorySwapMax=0 env FZ=--kinds "${EXTRA[@]}" python3 $G $n $s $V/fz/$o "$@" 2>&1 | cut -c1-240 | sed "s#$Q#<qt>#g" >$V/out/gen-$o.txt; grep -aE "valid programs|wrong [0-9]" $V/out/gen-$o.txt; }
EXTRA=(NOC=1); fz k3-seed3-noC 10000 3 "rel $Q/ftlc-0.5.5/ftlc" "oldbase $H/verify/c55/baseline/build/ftlc" "five $V/k3/sixfix/build/ftlc" "base $V/k3/baseline/build/ftlc"
EXTRA=(); fz k3-seed5 10000 5 "rel $Q/ftlc-0.5.5/ftlc" "oldbase $H/verify/c55/baseline/build/ftlc" "five $V/k3/sixfix/build/ftlc" "base $V/k3/baseline/build/ftlc"
fz k3-seed1-on 1500 1 "rel $Q/ftlc-0.5.5/ftlc" "oldon $H/verify/c55/everything/build/ftlc $SW" "on $V/k3/everything/build/ftlc $SW"
echo GEN2 DONE
