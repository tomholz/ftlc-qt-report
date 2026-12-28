#!/bin/bash
# rebuilds of the application: only the files that a change makes stale, front end + code generation. One file: all threads for it; several: 24 at once
cd "$(dirname "$0")/.."; I=scripts/idle.sh; P="python3 scripts/par.py"
for r in 1 2; do for c in base l4s; do for l in one-median one-mainwindow one-worst; do ONLYFILE=raw/lists/$l JOBS=24 CAP=8G $I $P e-$l-$c.$r $c app S 0 1; done
 for l in hdr-item hdr-qstring; do ONLYFILE=raw/lists/$l CAP=14G NEED=15000 $I $P e-$l-$c.$r $c app S 0 24; done; done; done; echo SESSION DONE
