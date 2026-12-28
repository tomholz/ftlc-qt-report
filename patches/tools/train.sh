#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# train.sh switches|stages: the 50 programs of src/tools/train (the release has no tests; these come closest), compiled at -O3
#  switches: with the combined compiler, each switch, each program as one file and with a second file; bytes compared with switches off, and output compared where bytes differ
#  standalone: the released source plus one patch, against the released source
#  stages: the compilers that self.sh built with LAZY and with ALL must make the same programs as the one built with switches off
P=$(cd "$(dirname "$0")/.." && pwd); D=$P/work/train; mkdir -p $D; cd $D; . ${QT_ROOT:?}/scratch/bc/integrate/levers.sh; export FTLC_NOCACHE=1 FTLC_JOBS=2
echo 'static int unused_helper(int x) { return x * 2; } int ftlc_second_file(int x) { return x + 1; }' >x2.cpp; cp x2.cpp x2c.c
S=$P/work/self/src/tools/train
c1(){ n=$1; cc=$2; f=$3; two=$4; shift 4; b=$(basename $f); o=$D/$n/$b.$two; mkdir -p $D/$n; x=; [ $two = 2 ] && { x=x2.cpp; [ ${f##*.} = c ] && x=x2c.c; }
  std=-std=c++23; [ ${f##*.} = c ] && std=-std=c23; env "$@" $cc $std -O3 -w $f $x -o $o >$o.log 2>&1 || echo "compile failed" >>$o.log; }
export -f c1; export D P
all(){ n=$1; cc=$2; shift 2; for two in 1 2; do ls $S/*.c $S/*.cpp | xargs -P 6 -I{} bash -c 'n=$1; cc=$2; two=$3; shift 3; f=${!#}; set -- "${@:1:$#-1}"; c1 $n $cc $f $two "$@"' _ $n $cc $two "$@" {}; done; }
cmpall(){ n=$1; ref=$2; same=0; ranok=0; bad=; nof=0
  for o in $ref/*.[12]; do b=${o##*/}; if [ ! -e $n/$b ]; then nof=$((nof+1)); bad="$bad missing:$b"; elif cmp -s $o $n/$b; then same=$((same+1)); else
    mkdir -p $D/r1 $D/r2; cp $o prog; a=$(cd r1; echo "3 1 2" | timeout 10 ../prog a b 2>&1 | head -c 200000 | sha256sum; echo ${PIPESTATUS[1]}); cp $n/$b prog; c=$(cd r2; echo "3 1 2" | timeout 10 ../prog a b 2>&1 | head -c 200000 | sha256sum; echo ${PIPESTATUS[1]})
    [ "$a" = "$c" ] && ranok=$((ranok+1)) || bad="$bad $b"; fi; done
  echo "$n vs $ref: of $(ls $ref/*.[12] | wc -l) programs $same byte-identical, $ranok differ in bytes but print the same, other:${bad:- none}"; }
C=$P/work/cc/c-all/build/ftlc
if [ $1 = again ]; then for v in LAZY LVL ALL; do cmpall $v off; done
elif [ $1 = nolazy ]; then . ${QT_ROOT:?}/scratch/bc/integrate/levers.sh; all nl-off $P/work/cc/c-all/build/ftlc X=1; all nl-on $P/work/cc/c-all/build/ftlc $NOLAZY; cmpall nl-on nl-off
elif [ $1 = standalone ]; then all rel $P/work/st/s-none/build/ftlc X=1
 for v in INDEX:FTLC_FAST_OPS=1 MEMO:FTLC_FAST_OPMEMO=1 SIG:FTLC_FAST_SIG=1 ACC:FTLC_FAST_ACCESS=1 LINK:FTLC_FAST_LINK=1 WIDE:FTLC_LATE_WIDE=1 ARMS:FTLC_X_ARMS=1 HDR:FTLC_HDRMEMO=1 HFR:FTLC_LAZYALL=2 LAZY:FTLC_LAZYALL=1; do
  all rel-${v%%:*} $P/work/st/s-${v%%:*}/build/ftlc ${v#*:}; cmpall rel-${v%%:*} rel; done
elif [ $1 = switches ]; then all off $C X=1; ls off/*.log | xargs grep -l 'compile failed' | sed 's/^/not compiled with switches off: /'
 for v in INDEX:FTLC_FAST_OPS=1 MEMO:FTLC_FAST_OPMEMO=1 SIG:FTLC_FAST_SIG=1 SCR:FTLC_FAST_SCRATCH=1 ACC:FTLC_FAST_ACCESS=1 LINK:FTLC_FAST_LINK=1 WIDE:FTLC_LATE_WIDE=1 ARMS:FTLC_X_ARMS=1 HDR:FTLC_HDRMEMO=1 HFR:FTLC_LAZYALL=2 LAZY:FTLC_LAZYALL=1 LVL:FTLC_X_LEVEL=0; do
  all ${v%%:*} $C ${v#*:}; cmpall ${v%%:*} off; done; all ALL $C $ALL; cmpall ALL off
else for v in off LAZY ALL; do all st-$v $P/work/self/build/two.$v X=1; [ $v = off ] || cmpall st-$v st-off; done; cmpall st-off off 2>/dev/null; fi
