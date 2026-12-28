#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# mkcc.sh <name> <TAG,TAG,...>: build a compiler from "fixed" plus the changes with these tags -> work/cc/<name>/build/ftlc
set -e
P=$(cd "$(dirname "$0")/.." && pwd); S=${QT_ROOT:?}/scratch; D=$P/work/cc/$1
[ -e "$D" ] && { echo "$D exists"; exit 1; }
mkdir -p $D/build; cp -r $S/ftlcfix28/build/gen $D/build/gen
python3 $P/tools/split.py $S/ftlcfix28/src $S/bc/re28/tree/src $D/src "$2"
cd $D; FTLC_NOCACHE=1 $S/../ftlc-0.4.28/ftlc -std=c++23 -O3 -w -Isrc -Ibuild/gen src/unity.cpp -static -o build/ftlc 2>&1 | tail -5
ls build/ftlc >/dev/null && echo "$1 built"
