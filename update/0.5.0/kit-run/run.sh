#!/bin/bash
# kit on 0.5.0: build three compilers with the published script, then the Widgets program with each, two rounds, one at a time
cd .; K=$PWD/stage/kit; O=$PWD/upd/kit050
$K/build_compilers.sh <ftlc 0.5.0 source> <ftlc 0.5.0 binary> $O/compilers sixfix baseline everything > $O/compilers.log 2>&1 || { echo "compiler build failed"; exit 1; }
sha256sum $O/compilers/*/build/ftlc > $O/sha.txt
W="systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7"
ON="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
for r in 1 2; do
  for n in sixfix baseline; do
    while [ $(awk '{print int($1)}' /proc/loadavg) -ge 3 ]; do sleep 10; done
    $K/build_widgets.py --ftlc $O/compilers/$n/build/ftlc --qtbase $K/../../kit/work/fresh/qtbase --work $PWD/upd/w --name k050-$n-$r --wrap "$W" > $O/$n.$r.txt 2>&1
  done
  while [ $(awk '{print int($1)}' /proc/loadavg) -ge 3 ]; do sleep 10; done
  env $ON $K/build_widgets.py --ftlc $O/compilers/everything/build/ftlc --qtbase $K/../../kit/work/fresh/qtbase --work $PWD/upd/w --name k050-everything-$r --wrap "$W" > $O/everything.$r.txt 2>&1
done
echo done
