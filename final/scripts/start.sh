#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# start.sh <row>...: start the app built by a row, never with network: run2/iso.sh (offscreen, 10 s) and wayland/shot.sh (hidden desktop, screenshot after 3 s)
H=$(cd "$(dirname "$0")/.." && pwd); Q=${QT_ROOT:?}; mkdir -p $H/raw/start
for n; do p=$H/work/out/app-$n.1; d=$H/work/start/$n; mkdir -p $d/home $d/shot
  timeout 40 $Q/scratch/run2/iso.sh $p $d/home 10 >$H/raw/start/$n.iso.txt 2>&1; echo "$n: iso exit $? (124 = still running after 10 s, stopped by the script), $(wc -l <$H/raw/start/$n.iso.txt) lines"
  timeout 60 $Q/ftlc-shim/wayland/shot.sh $p $d/shot 8 >$H/raw/start/$n.shot.txt 2>&1; cat $H/raw/start/$n.shot.txt; ls -l $d/shot/shot.png; cp $d/shot/app.log $H/raw/start/$n.shot-app.txt; done
