#!/bin/bash
# step.sh <name> <patch against 0.4.28 chain>...: carries one change over. work/o/<name> = previous 0.4.28 tree + patches (no fuzz);
# work/n/<name> = previous 0.5.0 tree with the same change merged three-way (conflicts left marked and listed). work/last names the previous step.
set -e; cd "$(dirname "$0")/../work"; n=$1; shift; p=$(cat last); mkdir -p o n; mkdir o/$n n/$n; cp -r o/$p/src o/$n/src; cp -r n/$p/src n/$n/src
for x in "$@"; do (cd o/$n; patch -p1 -F0 -s --no-backup-if-mismatch <"$x"); done
(cd o/$n/src && find . -type f) | sed 's,^\./,,' | while read -r f; do cmp -s o/$n/src/$f o/$p/src/$f && continue
  [ -e o/$p/src/$f ] || { mkdir -p $(dirname n/$n/src/$f); cp o/$n/src/$f n/$n/src/$f; echo "new: $f"; continue; }
  [ -e n/$p/src/$f ] || { echo "GONE: $f"; continue; }
  c=0; git merge-file -L 0.5.0 -L before -L change --diff3 n/$n/src/$f o/$p/src/$f o/$n/src/$f || c=$?; echo "$c conflicts: $f"; done
echo $n >last
