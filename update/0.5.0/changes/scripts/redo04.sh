#!/bin/bash
# redo04.sh: merge the header memo again from scratch and settle it (development helper)
set -e; cd "$(dirname "$0")/../work"; t=old/$(date +%s); mkdir -p $t; mv o/04 $t/o; mv n/04 $t/n; echo 03 >last
../scripts/step.sh 04 $(ls $PWD/../../patches/series/04-*.patch) >/dev/null; python3 ../scripts/resolve04.py; ../../baseline/scripts/build.sh $PWD/n/04
