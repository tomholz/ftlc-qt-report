#!/bin/bash
# core.sh <row>...: ftlc-shim/tests/core19.sh with the compiler and switches of a row. The test tool keeps helper objects per compiler binary, so each row
# gets its own copy of the compiler with the row's name added at the end of the file (same code, other hash): no object made with other switches is used.
H=$(cd "$(dirname "$0")/.." && pwd); Q=$H/../../..; . $H/scripts/sw.sh; mkdir -p $H/raw/core $H/work/cc $H/work/core
for n; do row $n; c=$H/work/cc/ftlc.$n; cp $F $c; echo "row $n" >>$c
  { echo "# row $n, switches: $E"; env $E FTLC=$c flock ${LOCK:-$Q/scratch/bc/big.lock} bash $Q/ftlc-shim/tests/core19.sh $H/work/core/$n; } >$H/raw/core/$n.txt 2>&1
  echo "$n: $(grep -c ^SAME $H/raw/core/$n.txt) SAME, $(grep -c ^DIFF $H/raw/core/$n.txt) DIFF"; done
