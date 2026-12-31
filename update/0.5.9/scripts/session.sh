#!/bin/bash
# session.sh: the measurements of README.md; Widgets rows, then application rows, two rounds each, rows alternating, nothing else of ours running.
# Rows of 0.5.7 are measured again in the same session for comparison. Each build waits for a low load.
# qtb59 and qt59 build Qt with one `static` less (qbytearrayalgorithms.h): Widgets from the copy in work/wk2, the application through a private bind mount.
cd "$(dirname "$0")/.."; . scripts/sw.sh; H=$PWD; A=<qt>/qtbase/src/corelib/text/qbytearrayalgorithms.h
idle(){ for i in $(seq 20); do l=$(cut -d' ' -f1 /proc/loadavg); [ ${l%.*} -lt 2 ] && break; sleep 3; done; echo "$(date +%T) load $l, $(free -m | awk '/^Mem/{print $7}') MB available"; }
date; for r in 1 2; do for n in rel59 min59 b59 off59 e59 b57 e57 fix57 dead59 qtb59 qt59; do idle
  case $n in qt*) row $n; echo "## $n.$r"; scripts/w2.sh $n.$r $F $E;; *) scripts/wr.sh $r $n;; esac; done; done; echo WIDGETS DONE
for r in 1 2; do for n in e59 b59 e57 b57 qt59; do idle
  case $n in qt*) unshare --map-current-user --keep-caps -m bash -c "mount --bind $H/work/ov/qbytearrayalgorithms.h $A && scripts/run.sh app $r $n";; *) scripts/run.sh app $r $n;; esac; done; done; echo APP DONE
ROUND=1 scripts/start.sh b59 e59; cmp work/wk/widgets-b59.1 work/wk/widgets-off59.1 && echo off identical; date; echo SESSION DONE
