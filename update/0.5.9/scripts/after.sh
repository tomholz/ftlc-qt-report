#!/bin/bash
# after.sh: follow-up checks after the timed session, side by side (raw/after.log)
cd "$(dirname "$0")/.."; H=$PWD; S=<tmp> Q=<qt>; export FTLC_NOCACHE=1
kit(){ rm -rf $S/kc; bash ../stage/kit/build_compilers.sh $Q/scratch/src059-clean $Q/ftlc-0.5.9/ftlc $S/kc sixfix baseline everything >/dev/null 2>$S/kc.err || cat $S/kc.err
  for p in "sixfix six" "baseline baseline" "everything everything"; do set -- $p; cmp $S/kc/$1/build/ftlc work/$2/build/ftlc && echo "kit $1 = measured $2"; done; rm -rf $S/kc; }
kit > $S/a1 2>&1 & (python3 $Q/ftlc-shim/tools/check_issues.py $Q/ftlc-0.5.7/ftlc $Q/ftlc-0.5.9/ftlc > raw/issues-all-rel.txt 2>&1; echo "older issue texts: $(grep -c ^same raw/issues-all-rel.txt) same, $(grep -c ^CHANGED raw/issues-all-rel.txt) changed"; grep -A2 ^CHANGED raw/issues-all-rel.txt) > $S/a2 2>&1 &
(scripts/local.sh $H/../stage/update/0.5.9/regressions/per-file-local-types > raw/local-types.txt; scripts/chk_regs.sh > raw/regs-0.5.9.txt 2>&1) & wait; cat $S/a1 $S/a2; python3 scripts/tables.py > raw/tables.md; echo AFTER DONE
