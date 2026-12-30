#!/bin/bash
# five.sh: Widgets program with one part of the smallest fix set left out at a time (raw/kit/five-*.txt, summary raw/five.txt). 0.5.6 has #1040 itself: four parts are left.
cd "$(dirname "$0")/.."; S="issue-116 issue-116c issue-119 enumerator-struct"; P=$PWD/../stage/update/0.5.5/patches; rm -rf work/five; mkdir -p work/five
for x in all $S; do t=$PWD/work/five/$x; mkdir $t; cp -r work/clean/src $t/src; for n in $S; do [ $n = $x ] || (cd $t; patch -s -p1 -F0 --no-backup-if-mismatch <$P/$n.patch) || echo "$x: $n fails"; done
  [ $x = all ] && { diff -rq $t/src work/six/src && echo "all = work/six"; continue; }
  scripts/build.sh $t >/dev/null; echo "## left out: $x"; TOP=20 scripts/w.sh five-$x $t/build/ftlc; done
