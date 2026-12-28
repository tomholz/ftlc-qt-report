#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# self2.sh: the same question with a compiler that can compile QtCore: build the baseline source (0.4.28 + 01) as two files with the combined compiler,
# switches off, delayed bodies, and all switches; then run the 19 QtCore tests with each result (and compare the programs with the baseline's)
P=$(cd "$(dirname "$0")/.." && pwd); W=$P/work/self2; mkdir -p $W/build; . ${QT_ROOT:?}/scratch/bc/integrate/levers.sh; cd $W
[ -d src ] || cp -r ${QT_ROOT:?}/scratch/ftlcfix28/src src; [ -d build/gen ] || cp -r $P/work/cc/c-none/build/gen build/gen; cp $P/work/self/extra.cpp .
b(){ n=$1; shift; mkdir -p $P/work/cc/self-$n/build
  env FTLC_NOCACHE=1 FTLC_JOBS=6 "$@" taskset -c 0-7 $P/work/cc/c-all/build/ftlc -std=c++23 -O3 -w -Isrc -Ibuild/gen src/unity.cpp extra.cpp -static -o $P/work/cc/self-$n/build/ftlc 2>&1 | tail -3
  echo "$n: sha $(sha256sum <$P/work/cc/self-$n/build/ftlc | cut -c1-16)"; }
b off X=1; b lazy FTLC_LAZYALL=1; b all $ALL
for n in off lazy all; do $P/tools/core.sh self-$n self-$n X=1; done
