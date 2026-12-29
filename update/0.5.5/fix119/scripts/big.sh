#!/bin/bash
# big.sh <tag> <compiler> <n> <seed>...: released, old part and one candidate
cd "$(dirname "$0")/.."; Q=<qt>; t=$1 c=$2 n=$3; shift 3
for s; do FZ=--kinds python3 scripts/fuzz_overload_files.py $n $s work/fz-$t-$s "rel $Q/ftlc-0.5.5/ftlc" "old $Q/scratch/report/v055/reduce2/x119/build/ftlc" "new $c" | cut -c1-240; done >raw/fuzz-$t.txt 2>&1
