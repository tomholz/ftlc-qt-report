#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# app.sh <compiler> <name> [ENV=..]...: the whole app under both locks, cap 19500M, 12 back-end threads; report raw/<name>.txt, program work/<name>.bin
QT=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}
R=$(cd "$(dirname "$0")/.." && pwd); Q=${QT:?root folder of the Qt work}/scratch; F=$1; n=$2; shift 2
flock $Q/bc/big2.lock flock $Q/bc/big.lock bash -c "free -m | sed -n 2p > $R/work/$n.free; exec timeout 900 env CAP=${CAP:-19500M} PIN=0-23 TAIL=200000 J=12 \"\$@\" python3 $Q/bc/integrate/apprun.py $F $Q/app-cmd.json $R/work/$n.bin" _ "$@" > $R/raw/$n.txt 2>&1
{ echo "free -m before the run:"; cat $R/work/$n.free; } >> $R/raw/$n.txt; grep -aE "^rc|^WALL|error|^MEM|^Mem" $R/raw/$n.txt | cut -c1-200
