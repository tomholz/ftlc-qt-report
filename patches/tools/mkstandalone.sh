#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# mkstandalone.sh: standalone/<idea>.patch = one idea with its switch helper against the RELEASED source; optional/ = the token check on top of 14 alone
P=$(cd "$(dirname "$0")/.." && pwd); S=${QT_ROOT:?}/scratch; W=$P/work/ser; cd $W; ln -sfn $S/src28-clean/src t00
declare -A N=([HDR]=04-header-memo [INDEX]=05-operator-index [MEMO]=06-operator-result-memo [ACC]=08-friend-access [ARMS]=09-virtual-dispatcher-cases [WIDE]=10-wide-dispatcher-once [HFR]=11-hidden-friends [SIG]=12-signature-hash [LINK]=13-lazy-link-key [LAZY]=14-delayed-bodies)
mk(){ diff -ruN -x '*.orig' -x '*.rej' $1/ $2/ | sed -E '/^diff /d; s#^(---|\+\+\+) [a-z0-9]+/([^\t]*)\t.*#\1 \2#; s#^--- #--- a/src/#; s#^\+\+\+ #+++ b/src/#'; }
for t in "${!N[@]}"; do ln -sfn $P/work/st/s-$t/src x$t; o=$P/standalone/${N[$t]}.patch
  { echo "${N[$t]}, for the released 0.4.28 source (no other patch needed). Description: ../series/${N[$t]}.patch"; echo; echo "---"; mk t00 x$t; } >$o
  x=$W/st.$$.$t; mkdir $x; cp -r $S/src28-clean/src $x/src; (cd $x; patch -p1 -F0 --no-backup-if-mismatch <$o >log 2>&1 && diff -r -x '*.orig' src $P/work/st/s-$t/src >/dev/null && echo "applies to the released source: ${o##*/} +$(grep -c '^+[^+]\|^+$' $o) -$(grep -c '^-[^-]\|^-$' $o)" || echo "FAILS $o"); done
