#!/bin/bash
# time.sh <ftlc>...: wall time of `ftlc -fsyntax-only` (best of 3) for 2,000 to 16,000 vector types, on CPU 2
cd "$(dirname "$0")"; t=$(mktemp -d)
for n in 2000 4000 8000 16000; do python3 gen.py $n >$t/a.cpp; for c; do b=999
  for i in 1 2 3; do s=$( { /usr/bin/time -f %e env FTLC_NOCACHE=1 taskset -c 2 $c -w -fsyntax-only $t/a.cpp; } 2>&1 | tail -1); b=$(echo "$s $b" | awk '{print ($1<$2)?$1:$2}'); done
  echo "n=$n $c: $b s"; done; done; rm -rf $t
