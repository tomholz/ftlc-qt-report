#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# app.sh <name> <ENV=..>...: the whole app with ftlc.merged under both locks, cap 19500M; result in app-out/<name>.txt, program app-out/<name>.bin
# JSON=<cmd.json> builds something else (the test runner); J = back-end threads (12)
B=${QT_ROOT:?}/scratch/bc; I=$B/integrate; n=$1; shift; mkdir -p $I/app-out; cd $I
flock $B/big2.lock flock $B/big.lock timeout 900 env CAP=19500M PIN=0-23 STAT=1 TAIL=45 J=${J:-12} "$@" python3 apprun.py ${F:-$I/ftlc.merged} ${JSON:-${QT_ROOT:?}/scratch/app-cmd.json} $I/app-out/$n.bin > $I/app-out/$n.txt 2>&1
grep -a "error" $I/app-out/$n.txt | head -5 | cut -c1-250; python3 appsum.py app-out/$n.txt
