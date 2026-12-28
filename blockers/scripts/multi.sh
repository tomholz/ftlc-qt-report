#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# multi-file reproducers that have no issue of their own (or only a comment): stock 0.4.28, fixed, the six fixes, g++
B=$(cd $(dirname $0)/..; pwd); Q=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}; R=$Q/ftlc-shim/repros; W=$B/work/multi; mkdir -p $W; cd $W; export FTLC_NOCACHE=1
t(){ n=$1; shift; printf '%s' "$n"; for c in $Q/ftlc-0.4.28/ftlc $Q/scratch/ftlcfix28/build/ftlc.p28 $B/work/v/six/build/ftlc.six gxx; do rm -f *.o out; 
 if [ $c = gxx ]; then r=0; o=; for f in "$@"; do [[ $f = *.c ]] && { gcc -w -c $f -o $(basename $f).o 2>log || r=1; } || { g++ -w -std=c++23 -c $f -o $(basename $f).o 2>log || r=1; }; o="$o $(basename $f).o"; [ $r = 0 ] || break; done; [ $r = 0 ] && { g++ $o -o out 2>log || r=1; }
 else timeout 60 $c -w -std=c++23 "$@" -o out >log 2>&1; r=$?; fi
 if [ $r = 0 ]; then timeout 10 ./out >o.txt 2>&1; r="ran:$?($(head -c 30 o.txt | tr '\n' ' '))"; else r="compile error: $(sed 's/\x1b\[[0-9;]*m//g' log | grep -m1 error | sed 's/.*error: //' | cut -c1-80)"; fi; printf ' | %s' "$r"; done; echo; }
echo "reproducer | stock | fixed | six fixes | g++"
for d in "$@"; do f=$(ls $R/$d/*.cpp $R/$d/*.cc $R/$d/*.c 2>/dev/null); t $d $f; done
