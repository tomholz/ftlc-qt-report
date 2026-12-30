#!/bin/bash
# session.sh: the measurements of FINDINGS.md, on an otherwise idle machine; Widgets rows, then application rows, two rounds each, rows alternating
cd "$(dirname "$0")/.."
idle(){ for i in $(seq 100); do l=$(cut -d' ' -f1 /proc/loadavg); [ ${l%.*} -lt 2 ] && break; sleep 3; done; echo "$(date +%T) load $l, $(free -m | awk '/^Mem/{print $7}') MB available"; }
date; for r in 1 2; do for n in rel56 min56 b56 scan56 off56 e56 rel55 b55 scan55 e55; do idle; scripts/wr.sh $r $n; done; done; echo WIDGETS DONE
for r in 1 2; do for n in e56 b56 scan56 e55 b55 scan55; do scripts/run.sh app $r $n; done; done; echo APP DONE
ROUND=1 scripts/start.sh b56 e56; cmp work/wk/widgets-b56.1 work/wk/widgets-scan56.1 && echo scan identical; cmp work/wk/widgets-b56.1 work/wk/widgets-off56.1 && echo off identical; date; echo SESSION DONE
