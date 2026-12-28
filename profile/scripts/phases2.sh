#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# phases2.sh : two more alternating runs, also counting user-space instructions (perf stat), which other load does not change
. "$(dirname "$0")/env.sh"
for i in 3 4; do
  uptime > $P/raw/phase-fixed-$i.txt;  CAP=8G STAT=1 $SLOT python3 $APPRUN $FIXED $W6 $P/out/w.fixed >> $P/raw/phase-fixed-$i.txt 2>&1; uptime >> $P/raw/phase-fixed-$i.txt
  uptime > $P/raw/phase-levers-$i.txt; CAP=8G STAT=1 $SLOT env $ALL python3 $APPRUN $LEVERS $W6 $P/out/w.levers >> $P/raw/phase-levers-$i.txt 2>&1; uptime >> $P/raw/phase-levers-$i.txt
done
echo PHASESDONE
