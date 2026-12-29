#!/bin/bash
# start.sh <program name in out/>...: start it, never with network: offscreen for 10 s, then on a hidden desktop with a screenshot
H=$(cd "$(dirname "$0")/.." && pwd); Q=$H/../../..; mkdir -p $H/raw/start
for n; do p=$H/out/$n; d=$H/work/start/$n; mkdir -p $d/home $d/shot
  timeout 40 $Q/scratch/run2/iso.sh $p $d/home 10 >$H/raw/start/$n.iso.txt 2>&1; echo "$n: exit $? (124 = still running after 10 s, stopped by the script), $(wc -l <$H/raw/start/$n.iso.txt) lines"
  timeout 60 $Q/ftlc-shim/wayland/shot.sh $p $d/shot 8 >$H/raw/start/$n.shot.txt 2>&1; tail -2 $H/raw/start/$n.shot.txt; cp $d/shot/shot.png $H/raw/start/$n.png; cp $d/shot/app.log $H/raw/start/$n.shot-app.txt; done
