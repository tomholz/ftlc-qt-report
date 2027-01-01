#!/bin/bash
# two-out.sh: Widgets program with one of the four fixes of the smallest set left out (raw/kit/out-*.txt, summary raw/two-out.txt)
cd "$(dirname "$0")/.."; S="static-of-header-as-argument member-body-own-copy template-declared-again inline-declared-elsewhere"; rm -rf work/two; mkdir -p work/two
for x in all $S; do t=$PWD/work/two/$x; mkdir $t; cp -rL work/clean/src $t/src; for n in $S; do [ $n = $x ] || (cd $t; patch -s -p1 -F0 --no-backup-if-mismatch <../../../patches/$n.patch) || echo "$x: $n fails"; done
  [ $x = all ] && { diff -rq $t/src work/six/src && echo "all = work/six"; continue; }
  scripts/build.sh $t >/dev/null; echo "## left out: $x"; TOP=20 scripts/w.sh out-$x $t/build/ftlc; done
