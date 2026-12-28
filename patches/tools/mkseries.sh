#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# mkseries.sh: write series/NN-*.patch (each against the one before it) from the trees in work/cc, then apply them in order to the clean source and compare the result with the measured source
P=$(cd "$(dirname "$0")/.." && pwd); S=${QT_ROOT:?}/scratch; W=$P/work/ser; mkdir -p $W; cd $W; ln -sfn $S/src28-clean/src t00; ln -sfn $S/ftlcfix28/src t01
for d in $P/work/cc/q*; do n=${d##*/}; n=${n:1:2}; ln -sfn $d/src t$n; done; ln -sfn $S/bc/re28/tree/src t17
prev=00; for h in $P/series/headers/*.txt; do b=$(basename $h .txt); n=${b:0:2}
  diff -ruN -x '*.orig' -x '*.rej' t$prev/ t$n/ | sed -E '/^diff /d; s#^(---|\+\+\+) t[0-9]+/([^\t]*)\t.*#\1 \2#; s#^--- #--- a/src/#; s#^\+\+\+ #+++ b/src/#' >$W/$b.diff
  { echo "Subject: [$n/17] ${b:3}"; echo; cat $h; echo; echo "Lines: +$(grep -c '^+[^+]\|^+$' $W/$b.diff) -$(grep -c '^-[^-]\|^-$' $W/$b.diff)"; echo "---"; cat $W/$b.diff; } >$P/series/$b.patch; prev=$n; done
x=$W/check.$$; mkdir $x; cp -r $S/src28-clean/src $x/src; cd $x
for p in $P/series/[0-9]*.patch; do patch -p1 -F0 --no-backup-if-mismatch <$p >log 2>&1 && ! grep -q 'offset\|fuzz' log && echo "applies cleanly: ${p##*/} $(grep ^Lines $p)" || { echo "FAILS: $p"; cat log; }; done
diff -r -x '*.orig' $x/src $S/bc/re28/tree/src && echo "result = the measured 'levers' source, all files"
