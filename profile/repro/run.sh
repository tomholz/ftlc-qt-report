#!/bin/bash
# run.sh <kind> <n>... : FTLC=<compiler>; prints read and analysis time in ms
H=$(cd "$(dirname "$0")"; pwd); F=${FTLC:-ftlc}; W=${W:-$(mktemp -d)}; k=$1; shift
for n in "$@"; do python3 $H/gen.py $k $n $W/$k$n
  for r in 1 2; do (cd $W/$k$n; FTLC_NOCACHE=1 $F -w --time *.cpp -o a.out 2>&1 | awk -v n=$n '/error/{print} /lex \+/{l=$4} /parse \+/{p=$4} END{printf "n=%d  read %.1f ms  analysis %.1f ms\n",n,l/1000,p/1000}'); done; done
