#!/bin/bash
# safety.sh <tree>...: with the changed compiler, builds ftlc's own source and the programs of src/tools/train (each alone, and
# with a second file), and compares every output byte for byte with that of an unchanged compiler built the same way
cd $(dirname $0)/../work; W=${W:-${TMPDIR:-/tmp}/safety}; mkdir -p $W; echo 'int second_file;' > $W/second.cpp
S=$PWD/trees/stock/src/tools/train; export FTLC_NOCACHE=1
one() { # tree
  local c=$PWD/trees/$1/build/ftlc o=$W/$1; mkdir -p $o
  (cd trees/stock; $c -std=c++23 -O3 -w -Isrc -Ibuild/gen src/unity.cpp -static -o $o/self) || echo "$1: self build failed"
  for f in $S/*; do b=$(basename $f); [ -f $f ] || continue
    case $b in *.cpp|*.c) ;; *) continue;; esac
    s=-std=c++23; [ ${b##*.} = c ] && s=
    (cd $S; $c $s -O3 -w $b -o $o/$b.1 2>$o/$b.1.err; $c $s -O3 -w $b $W/second.cpp -o $o/$b.2 2>$o/$b.2.err); done; }
[ -d $W/stock ] || one stock
for t in "$@"; do one $t; n=0 d=0; for f in $W/stock/*; do n=$((n+1)); cmp -s $f $W/$t/$(basename $f) || { d=$((d+1)); echo "$t: $(basename $f) differs"; }; done; echo "$t: $n files compared, $d differ"; done
