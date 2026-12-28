#!/bin/bash
# merge3.sh <fresh out dir> <0.4.28 tree with changes>: three-way merge of that tree's changes into clean 0.5.0 (base: clean 0.4.28); conflicts are left marked and listed
H=$(cd "$(dirname "$0")/.." && pwd); S=$H/../..; o=$1 t=$2; mkdir -p $o; cp -r $S/src50-clean/src $o/src || exit 1; n=0
while read -r f; do [ -e $S/src50-clean/src/$f ] || { echo "GONE in 0.5.0: $f"; continue; }
  git merge-file -L 0.5.0 -L 0.4.28 -L ours --diff3 $o/src/$f $S/src28-clean/src/$f $t/src/$f; c=$?; [ $c = 0 ] || echo "$c conflicts: $f"
done < <(cd $t/src && find . -type f | while read -r f; do cmp -s $f $S/src28-clean/src/$f || echo ${f#./}; done)
