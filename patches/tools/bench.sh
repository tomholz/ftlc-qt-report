#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# bench.sh <round> <list file>: each line of the list is "<name> <compiler dir under work/cc, or a path> [ENV=...]..."
# One Widgets build per line, one slot per build, cap 8 GB, pinned to cpus 0-7, 6 back-end jobs. Output: raw/widgets/<name>.<round>.txt
P=$(cd "$(dirname "$0")/.." && pwd); S=${QT_ROOT:?}/scratch; r=$1
while read -r name cc env; do
  [ -z "$name" ] && continue
  F=$cc; [ -e "$F" ] || F=$P/work/cc/$cc/build/ftlc
  o=$P/raw/widgets/$name.$r.txt; [ -s "$o" ] && continue
  { echo "# compiler $cc; switches: ${env:-none}"
    env $env CAP=8G $S/bc/slot python3 $P/tools/wrun.py $F $S/cache/w6.json $P/raw/bin/$name.$r; } >$o 2>&1
  { echo "sha256 $(sha256sum <$P/raw/bin/$name.$r | cut -c1-16) size $(stat -c %s $P/raw/bin/$name.$r)"; } >>$o 2>&1
done <$2
