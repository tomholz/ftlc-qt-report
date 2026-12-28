#!/bin/bash
# merge-next.sh <fresh out dir>: three-way merge of all speed and memory changes (0.4.28 "everything" tree) into the 0.5.0 baseline; base is the 0.4.28 baseline. Conflicts are left marked.
H=$(cd "$(dirname "$0")/.." && pwd); T=$H/../final/work/t; o=$1; mkdir -p $o; cp -r $H/work/base/src $o/src || exit 1
while read -r f; do [ -e $T/base/src/$f ] || { mkdir -p $(dirname $o/src/$f); cp $T/all/src/$f $o/src/$f; echo "new file: $f"; continue; }
  [ -e $H/work/base/src/$f ] || { echo "GONE in 0.5.0: $f"; continue; }
  git merge-file -L 0.5.0-baseline -L 0.4.28-baseline -L everything --diff3 $o/src/$f $T/base/src/$f $T/all/src/$f; c=$?; echo "$c conflicts: $f"
done < <(cd $T/all/src && find . -type f | while read -r f; do cmp -s $f $T/base/src/$f || echo ${f#./}; done)
