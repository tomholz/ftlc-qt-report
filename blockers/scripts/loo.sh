#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# leave-one-out: the Widgets program, then the 19 QtCore tests, with every compiler that lacks one group
B=$(cd $(dirname $0)/..; pwd); Q=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}
L="183 119 116c 125 116 138 169 211 216 fp 168 190 188 212 213 214 184 152 122 185 125a initlist 121 202 151 186 203 203b mem 139"
tr " " "\n" <<< "$L" | xargs -P2 -I{} $B/scripts/widgets.sh no-{} $B/work/v/no-{}/build/ftlc.no-{} >> $B/raw/loo-widgets.txt
for g in $L; do echo "== no-$g"; $Q/scratch/bc/slot python3 $B/scripts/core.py $B/work/v/no-$g/build/ftlc.no-$g $B/work/c-no-$g; done >> $B/raw/loo-core19.txt
echo DONE >> $B/raw/loo-core19.txt
