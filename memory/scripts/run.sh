#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# run.sh <core|widgets> <compiler> <name> [ENV=...]: one build, cap 8G (core stays under 2 GB and takes no lock); report raw/<name>.txt, program work/<name>.bin
QT=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}
R=$(cd "$(dirname "$0")/.." && pwd); Q=${QT:?root folder of the Qt work}/scratch; S=$Q/bc/slot; case $1 in core) J1=$R/work/core.json; S=;; widgets) J1=$Q/cache/w6.json;; esac
F=$2; n=$3; shift 3
$S env CAP=8G TAIL=200000 J=6 "$@" python3 $Q/bc/integrate/apprun.py $F $J1 $R/work/$n.bin > $R/raw/$n.txt 2>&1; grep -aE "^rc|^WALL|error" $R/raw/$n.txt | cut -c1-200 | head -5
