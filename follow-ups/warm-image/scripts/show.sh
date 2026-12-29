#!/bin/bash
# show.sh <name> <steps>: run widgets.sh and print the result, the first 60 log lines and the programs' output
H=$(cd "$(dirname "$0")/.." && pwd); n=$1; $H/scripts/widgets.sh "$@"; sed 1d $H/raw/$n.txt | grep -a "^   " | cut -c1-150 | head -${L:-45}
for p in $H/out/$n-*; do echo "$(basename $p): $(QT_QPA_PLATFORM=offscreen timeout 20 $p 2>/dev/null | tr '\n' ' ') exit ${PIPESTATUS[0]}"; done
