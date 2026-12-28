#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
B=$(cd $(dirname $0)/..; pwd); Q=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}; cd $B
CMD=$B/work/w6-stockobjs.json scripts/widgets.sh minimal-stockobjs work/v/minimal/build/ftlc.minimal > raw/minimal-widgets.txt
H=40 CMD=$B/work/w6-stockobjs.json scripts/widgets.sh stock-stockobjs $Q/ftlc-0.4.28/ftlc > raw/stock-widgets-stockobjs.txt
