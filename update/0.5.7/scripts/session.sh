#!/bin/bash
# session.sh: the measurements of README.md; Widgets rows, then application rows, two rounds each, rows alternating.
# Rows of 0.5.6 are measured again in the same session for comparison. Each build waits for free memory and a low load.
cd "$(dirname "$0")/.."
# (Another session of ours kept a load of 2 to 3 all day with small compiler jobs, so the wait for a quiet machine is short.)
idle(){ for i in $(seq 10); do l=$(cut -d' ' -f1 /proc/loadavg); [ ${l%.*} -lt 2 ] && break; sleep 3; done; echo "$(date +%T) load $l, $(free -m | awk '/^Mem/{print $7}') MB available"; }
date; for r in 1 2; do for n in rel57 min57 b57 off57 e57 rel56 b56 scan56 e56; do idle; scripts/wr.sh $r $n; done; done; echo WIDGETS DONE
for r in 1 2; do for n in e57 b57 e56 b56 scan56; do scripts/run.sh app $r $n; done; done; echo APP DONE
ROUND=1 scripts/start.sh b57 e57; cmp work/wk/widgets-b57.1 work/wk/widgets-off57.1 && echo off identical; date; echo SESSION DONE
