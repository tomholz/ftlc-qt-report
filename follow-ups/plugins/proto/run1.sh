#!/bin/bash
# run1.sh <name> <compiler> [work folder] [extra kit options]: one capped Widgets build under the big lock; output raw/<name>.txt. Environment passes through.
R=<qt>/scratch/report; P=$R/plugins; n=$1 c=$2 w=${3:-$P/w}; shift 2; [ $# -gt 0 ] && shift
flock <qt>/scratch/bc/big2.lock flock <qt>/scratch/bc/big.lock python3 ${KIT:-$R/stage/kit}/build_widgets.py --ftlc $c --qtbase $R/kit/work/fresh/qtbase --work $w --name $n \
  --wrap "systemd-run --user --scope -q -p MemoryMax=10G -p MemorySwapMax=0 taskset -c 0-7" "$@" > $P/raw/$n.txt 2>&1
cat $P/raw/$n.txt
