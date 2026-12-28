#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# widgets.sh <tag> <compiler>: the Widgets program with one compiler, cap 8 GB; then run it offscreen
B=$(cd $(dirname $0)/..; pwd); Q=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}; O=$B/work/w; mkdir -p $O $B/raw/widgets; F=$(realpath $2)
CAP=${CAP:-8G} TAIL=1000000 $Q/scratch/bc/slot python3 $Q/scratch/bc/integrate/apprun.py $F ${CMD:-$Q/scratch/cache/w6.json} $O/$1.bin > $B/raw/widgets/$1.txt 2>&1
rc=$(head -1 $B/raw/widgets/$1.txt); n=$(grep -c 'error:' $B/raw/widgets/$1.txt); w=$(grep -o 'WALL.*KB' $B/raw/widgets/$1.txt)
if [ "$rc" = "rc 0" ]; then (cd $O; QT_QPA_PLATFORM=offscreen timeout 20 ./$1.bin > $1.out 2>$1.err; echo "exit $?" >> $1.out); s=$(sha256sum < $O/$1.bin | cut -c1-12); rm -f $O/$1.bin; echo "$1 $rc errors $n $w run: $(tr '\n' ' ' < $O/$1.out | cut -c1-200) sha $s"; else echo "$1 $rc errors $n $w"; grep 'error' $B/raw/widgets/$1.txt | sed 's/\x1b\[[0-9;]*m//g; s#${QT_ROOT:?}/##' | sed 's/.*error: //' | sort | uniq -c | sort -rn | head -${H:-6}; fi
