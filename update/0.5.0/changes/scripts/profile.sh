#!/bin/bash
# profile.sh <name> <tree> <seconds switches...>: one sampled Widgets build (cpu-clock, user space, 997 Hz, frame pointers) of a compiler built with symbols from <tree>; result raw/prof-<name>.txt
cd "$(dirname "$0")/.."; V=$PWD; Q=$V/../..; n=$1 t=$2; shift 2; mkdir -p work/prof; R=$V/../prof/scripts
b=work/prof/ftlc.$n.sym; [ -x $b ] || (cd $t; FTLC_SYMS=1 FTLC_NOCACHE=1 $Q/../ftlc-0.5.0/ftlc -std=c++23 -O3 -g -fno-omit-frame-pointer -w -Isrc -Ibuild/gen src/unity.cpp -static -o $V/$b) || exit 1
env X=1 "$@" CAP=8G J=6 flock $Q/bc/big.lock python3 $Q/bc/integrate/apprun.py $b $Q/cache/w6.json $V/work/prof/w.$n $V/work/prof/$n.data >work/prof/$n.log 2>&1; grep -a 'WALL\|^rc' work/prof/$n.log
$Q/bc/profile/perf/usr/bin/perf script -i work/prof/$n.data -F tid,time,ip >work/prof/$n.raw 2>/dev/null
python3 $R/agg.py $b work/prof/$n.raw work/prof/$n.pkl $(realpath $t); python3 scripts/lexflat.py work/prof/$n.pkl >raw/prof-$n.txt; head -60 raw/prof-$n.txt
