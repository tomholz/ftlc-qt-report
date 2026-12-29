#!/bin/bash
# shot.sh <name> [seconds]: isolated start (no network: inside the box) of forkbuild/instant/pf/app/<name> on a hidden KWin
# (report/fork/scripts/shot-box.sh); the picture is compared with the baselines of forkbuild/agent/shot
Q=<qt>/scratch; P=$Q/forkbuild/instant/pf; d=$P/shot/$1; [ -e $d ] && { echo "$d exists"; exit 1; }; mkdir -p $d
$Q/report/fork/scripts/shot-box.sh $P/app/$1 $d ${2:-8}; ls -la $d/shot.png; for r in $Q/forkbuild/agent/shot/*/shot.png; do cmp -s $r $d/shot.png && echo "same picture as $r"; done; wc -l $d/app.log
