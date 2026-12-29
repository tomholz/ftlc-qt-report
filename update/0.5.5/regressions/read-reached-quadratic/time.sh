#!/bin/bash
# time.sh <ftlc>... : for 500, 1000, 2000 and 4000 files, the best wall time of 3 compiles with each compiler
here=$(cd "$(dirname "$0")" && pwd); export FTLC_NOCACHE=1
for n in 500 1000 2000 4000; do d=$(mktemp -d); cd $d; python3 $here/gen.py $n
  for c; do best=999
    for r in 1 2 3; do t=$( { /usr/bin/time -f "%e" $c -w f*.cpp main.cpp -o p; } 2>&1 | tail -1); best=$(echo "$t $best" | awk '{print ($1<$2)?$1:$2}'); done
    echo "N=$n $c: $best s"; done; done
