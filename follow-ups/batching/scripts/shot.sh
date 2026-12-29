#!/bin/bash
# shot.sh <name> [seconds]: isolated start of batch/app/<name> on a hidden KWin (scripts/shot-box.sh of the fork report), picture compared with the baseline's
Q=<qt>/scratch; O=$Q/forkbuild/batch; d=$O/shot/$1; [ -e $d ] && { echo "$d exists"; exit 1; }; mkdir -p $d
$Q/report/fork/scripts/shot-box.sh $O/app/$1 $d ${2:-8}; ls -la $d/shot.png; for r in $Q/forkbuild/agent/shot/*/shot.png; do cmp -s $r $d/shot.png && echo "same picture as $r"; done; wc -l $d/app.log
