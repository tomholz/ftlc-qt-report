#!/bin/bash
# CC="<ftlc> ..." time.sh: the "parse + sema" time of `ftlc --time -w p/*.cpp -o p/app` (best of 3, CPU 2) for the same types in one file and in many
cd "$(dirname "$0")"; t=$(mktemp -d)
for cfg in "1 8000" "100 80" "400 20" "8000 1" "100 20" "200 20" "800 20"; do set -- $cfg; rm -rf $t/p; python3 gen.py $t/p $1 $2
  for c in $CC; do b=999
    for i in 1 2 3; do s=$( (cd $t && FTLC_NOCACHE=1 taskset -c 2 $c --time -w p/*.cpp -o p/app 2>&1) | sed 's/\x1b\[[0-9;]*m//g' | awk '/parse \+ sema/{printf "%.2f", $4/1e6}'); b=$(echo "$s $b" | awk '{print ($1<$2)?$1:$2}'); done
    echo "$1 files x $2 types, $c: $b s"; done; done; rm -rf $t
