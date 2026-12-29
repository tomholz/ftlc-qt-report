#!/bin/bash
# final.sh: the checks of the final compiler: full application through the snapshot (prefix.h: F1, prefix2.h: F2), first window, the
# 189 test programs (TF1, TF2), byte comparison plain / snapshot / resident snapshot (t3.sh, t4.sh), and QtCore with qt_pch.h (qtcore.py)
S=$(cd "$(dirname "$0")" && pwd); P=<qt>/scratch/forkbuild/instant/pf; W=<qt>/scratch/forkbuild/instant/w/split; Q=<qt>
export IDLE=20
for t in "1 prefix.h" "2 prefix2.h"; do set -- $t
  rm -rf $P/app/F$1 $P/app/F$1.ftlc $P/app/TF$1 $P/app/TF$1.ftlc $P/app/TF$1-out $P/shot/F$1
  FTLC_PREFIX_LOG=1 $S/app.sh F$1 $W/$2 24 | tail -1 | cut -c1-140
  $S/shot.sh F$1 2>&1 | tail -6
  CMD=$Q/scratch/forkbuild/agent/tests-cmd-O3.json OBJS=$Q/scratch/forkbuild/batch/app/objs-t1 RO="$(ls -d $Q/scratch/onecmd-cache/*/wrap | tr '\n' ' ')" FTLC_PREFIX_LOG=1 $S/app.sh TF$1 $W/$2 24 | tail -1 | cut -c1-140
  $S/tests.sh TF$1 | head -3
done
for t in "t3 prefix.h" "t3p2 prefix2.h"; do set -- $t
  CAP=14G $S/idle.sh $S/run.sh t3-${2%.h} bash $P/w/t3.sh $1 $W/$2 12 | cut -c1-110; tail -1 $S/../raw/fk-t3-${2%.h}.txt
  CAP=14G $S/idle.sh $S/run.sh t4-${2%.h} bash $P/w/t4.sh $1 $W/$2 12 | cut -c1-110; tail -2 $S/../raw/fk-t4-${2%.h}.txt
done
rm -rf $P/w/qtcore; CAP=14G $S/idle.sh $S/run.sh qtcore python3 $P/bin/qtcore.py $P/build/ftlc $P/w/qtcore $Q/qtbase/src/corelib/global/qt_pch.h 12 | cut -c1-110; tail -40 $S/../raw/fk-qtcore.txt
