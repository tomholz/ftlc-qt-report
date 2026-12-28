#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# core.sh <name> <compiler dir> [ENV=...]...: the 19 QtCore tests with one switch; then which programs are byte-identical to the baseline's
P=$(cd "$(dirname "$0")/.." && pwd); n=$1; c=$2; shift 2; O=$P/work/core/$n; mkdir -p $P/work/core $P/raw/core
F=$P/work/cc/$c/build/ftlc
{ echo "# compiler $c; switches: ${*:-none}"; env "$@" FTLC=$F bash ${QT_ROOT:?}/ftlc-shim/tests/core19.sh $O
  i=0; for b in $P/work/core/base/p_*; do case $b in *.*) continue;; esac; cmp -s $b $O/${b##*/} && i=$((i+1)); done; echo "programs byte-identical to the baseline: $i of 19"; } >$P/raw/core/$n.txt 2>&1
echo "$n: $(grep -c ^SAME $P/raw/core/$n.txt) SAME, $(grep -c ^DIFF $P/raw/core/$n.txt) DIFF, $(tail -1 $P/raw/core/$n.txt)"
