#!/bin/bash
# core19-warm.sh <name>: the 19 QtCore tests, each as an edit of main.cpp sent to one Widgets compile server; outputs compared with GCC's programs
H=$(cd "$(dirname "$0")/.." && pwd); Q=<qt>; n=$1; W=$H/work/w; s=()
for t in $Q/ftlc-shim/tests/p_*.cpp; do b=$(basename $t .cpp); s+=("$b:$W/main.cpp=$t"); done
X="FTLC_KEEP=1" $H/scripts/widgets.sh $n "${s[@]}" "bench:$W/main.cpp=$W/edit_bench.cpp" "h2:$W/main.cpp=$W/eb_h2.cpp"
mkdir -p $H/work/$n.w1 $H/work/$n.w2
for t in $Q/ftlc-shim/tests/p_*.cpp; do b=$(basename $t .cpp)
 f=$(cd $H/work/$n.w1; timeout 20 $H/out/$n-$b 2>/dev/null); g=$(cd $H/work/$n.w2; timeout 20 $Q/scratch/coreref/$b 2>/dev/null)
 [ -n "$g" ] && [ "$f" = "$g" ] && echo "SAME $b" || echo "DIFF $b"; done
