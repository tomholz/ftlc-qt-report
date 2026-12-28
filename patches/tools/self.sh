#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# self.sh: build the clean 0.4.28 source with the combined compiler, once per switch, as one file (docs/build.md) and as two files; compare with switches off
P=$(cd "$(dirname "$0")/.." && pwd); cd $P/work/self; . ${QT_ROOT:?}/scratch/bc/integrate/levers.sh; export FTLC_NOCACHE=1 FTLC_JOBS=6
b(){ n=$1; shift; for m in one two; do x=; [ $m = two ] && x=extra.cpp
  s=$(env "$@" taskset -c 0-7 /usr/bin/time -f 'T %e s %M KB' ${CC:-$P/work/cc/c-all/build/ftlc} -std=c++23 -O3 -w -Isrc -Ibuild/gen src/unity.cpp $x -static -o build/$m.$n 2>&1 | tail -3)
  echo "$m file(s), $n: $s sha $(sha256sum <build/$m.$n | cut -c1-16) $(cmp -s build/$m.off build/$m.$n && echo 'identical to off' || echo DIFFERENT)"; done; }
CC=$P/work/cc/c-none/build/ftlc b fixed X=1; b off X=1; b INDEX FTLC_FAST_OPS=1; b MEMO FTLC_FAST_OPMEMO=1; b SIG FTLC_FAST_SIG=1; b SCR FTLC_FAST_SCRATCH=1; b ACC FTLC_FAST_ACCESS=1; b LINK FTLC_FAST_LINK=1
b WIDE FTLC_LATE_WIDE=1; b ARMS FTLC_X_ARMS=1; b HDR FTLC_HDRMEMO=1; b HFR FTLC_LAZYALL=2; b LAZY FTLC_LAZYALL=1; b LVL FTLC_X_LEVEL=0; b NOLAZY $NOLAZY; b ALL $ALL
