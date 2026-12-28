#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# phase times, two runs each, alternating
. "$(dirname "$0")/env.sh"; mkdir -p $P/out
for i in 1 2; do
  uptime > $P/raw/phase-fixed-$i.txt;  CAP=8G $SLOT python3 $APPRUN $FIXED $W6 $P/out/w.fixed >> $P/raw/phase-fixed-$i.txt 2>&1
  uptime > $P/raw/phase-levers-$i.txt; CAP=8G $SLOT env $ALL python3 $APPRUN $LEVERS $W6 $P/out/w.levers >> $P/raw/phase-levers-$i.txt 2>&1
done
