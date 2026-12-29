#!/bin/bash
# w.sh <name> <compiler> [VAR=value...]: Widgets program with the kit as asked; console in raw/kit/<name>.txt
Q=<qt>; F=$Q/scratch/report/v055/fix119; n=$1 c=$2; shift 2
flock $Q/scratch/bc/big.lock env X=1 "$@" timeout 900 python3 $Q/scratch/report/stage/kit/build_widgets.py --ftlc $c --qtbase $Q/scratch/report/kit/work/fresh/qtbase --work $Q/scratch/report/upd/w055 --name $n --wrap "systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7" >$F/raw/kit/$n.txt 2>&1
echo "== $n"; cat $F/raw/kit/$n.txt | tail -12; sed 's/\x1b\[[0-9;]*m//g' $Q/scratch/report/upd/w055/widgets-$n.log | grep -a 'error: ' | sed 's/.*error: //' | sort | uniq -c | sort -nr | head
