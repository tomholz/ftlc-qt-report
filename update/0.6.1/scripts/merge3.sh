#!/bin/bash
# merge3.sh <out tree> <0.5.11 tree with our changes>: three-way merge of that tree's changes into clean 0.5.11
# (base: clean 0.5.11); conflicts are left marked and listed
W=$(cd "$(dirname "$0")/../work" && pwd); o=$1 t=$2; rm -rf $o; mkdir -p $o; cp -r $W/clean/src $o/src || exit 1
(cd $t/src && find . -type f | while read -r f; do cmp -s $f $W/clean511/src/$f || echo ${f#./}; done) | while read -r f; do
  [ -e $W/clean/src/$f ] || { [ -e $W/clean511/src/$f ] && echo "GONE in 0.5.11: $f" || { mkdir -p $(dirname $o/src/$f); cp $t/src/$f $o/src/$f; echo "new file of ours: $f"; }; continue; }
  git merge-file -L 0.6.1 -L 0.5.11 -L ours --diff3 $o/src/$f $W/clean511/src/$f $t/src/$f; c=$?; [ $c = 0 ] || echo "$c conflicts: $f"
done
