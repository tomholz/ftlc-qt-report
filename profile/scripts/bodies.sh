#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# bodies.sh : body analysis time, used and unused, with the baseline behaviour (all switches off) and with every switch except delayed bodies
. "$(dirname "$0")/env.sh"; R=$S/bc/re28/tree/build/ftlc.m28r
CAP=8G $SLOT env FTLC_REACH=1 python3 $APPRUN $R $W6 $P/out/w.r1 > $P/raw/bodies-off.txt 2>&1
CAP=8G $SLOT env $NOLAZY FTLC_REACH=1 python3 $APPRUN $R $W6 $P/out/w.r2 > $P/raw/bodies-nolazy.txt 2>&1
echo BODIESDONE
