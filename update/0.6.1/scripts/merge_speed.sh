#!/bin/bash
# merge_speed.sh: work/everything = the 0.5.11 baseline (work/baseline) plus what the 0.5.7 everything tree adds to the 0.5.7
# baseline (three-way merge per file; base: the 0.5.7 baseline). Conflicts are left marked and listed.
W=$(cd "$(dirname "$0")/../work" && pwd); O=$W/../../v0511/work; o=$W/everything; rm -rf $o; mkdir -p $o; cp -r $W/baseline/src $o/src || exit 1
(cd $O/everything/src && find . -type f | while read -r f; do cmp -s $f $O/baseline/src/$f || echo ${f#./}; done) | while read -r f; do
  [ -e $o/src/$f ] || { mkdir -p $(dirname $o/src/$f); cp $O/everything/src/$f $o/src/$f; echo "new file of ours: $f"; continue; }
  git merge-file -L 0.6.1-baseline -L 0.5.11-baseline -L ours --diff3 $o/src/$f $O/baseline/src/$f $O/everything/src/$f; c=$?; [ $c = 0 ] || echo "$c conflicts: $f"
done
