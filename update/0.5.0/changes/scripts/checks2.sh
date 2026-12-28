#!/bin/bash
# checks2.sh: 19 QtCore tests, first window, and the application's own tests for everything on (l4) and everything on except delayed bodies (l4s)
cd "$(dirname "$0")/.."; scripts/core.sh off memo l4 l4s
ROUND=${ROUND:-0} scripts/start.sh l4 l4s; for r in l4 l4s; do cmp work/start/$r/shot/shot.png ../baseline/work/start/new/shot/shot.png && echo "$r: first window is the same file as the 0.5.0 baseline's"; done
scripts/verify.sh l4 l4s
