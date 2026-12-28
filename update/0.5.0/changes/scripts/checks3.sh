#!/bin/bash
# checks3.sh: final checks. Programs of "all switches off" compared byte by byte with the baseline's; #493/#863/#864/#865 and 12,000 overloads on released, baseline, ours; #868-like header reuse with the memo off and on
cd "$(dirname "$0")/.."; V=$PWD; . scripts/sw.sh; row base; B=$F; REL=$V/../../../ftlc-0.5.0/ftlc; S=$V/../stage/issues; export FTLC_NOCACHE=1
scripts/core.sh base off; n=0; d=0; for t in work/core/base/*; do [ -f $t ] && [ -x $t ] || continue; n=$((n+1)); cmp -s $t work/core/off/$(basename $t) || { d=$((d+1)); echo "differs: $(basename $t)"; }; done; echo "QtCore tests, off against baseline: $n programs, $d differ"
cmp work/out/widgets-base.1 work/out/widgets-off.1 && echo "Widgets program, off against baseline: same bytes"; cmp work/out/app-base.1 work/out/app-off.1 && echo "Application, off against baseline: same bytes"
o=$V/work/up; mkdir -p $o; cd $o; row off
python3 $S/repro-73/gen.py 800 >co.cpp; python3 $S/repro-74/chain.py 400 auto >chain.cpp; python3 $S/repro-74/count.py 80 auto >count.cpp; python3 $S/repro-75/gen.py 400 builtin >elem.cpp; python3 $S/repro-75/gen.py 400 std >elemstd.cpp
python3 $V/../patches/gens/sig.py 12000; mv a.cpp sig.cpp; O=$V/../../../ftlc-0.4.28/ftlc
t(){ n=$1; shift; r=$(env "${@:1:$#-1}" bash -c '/usr/bin/time -f "%e s %M KB" timeout 120 $C -std=c++26 -O1 -w '$n.cpp' -o '$n.x' 2>&1 | grep -a "error:\| KB$" | cut -c1-120 | tail -2 | tr "\n" " "'); echo "$n | ${@: -1} | $r"; }
for i in 1 2; do for n in co chain count elem elemstd sig; do
  t $n X=1 C=$O 0.4.28; t $n X=1 C=$REL 0.5.0; t $n X=1 C=$B baseline; done
  t co FTLC_FAST_COAWAIT=1 C=$A ours; t chain FTLC_AUTO_MEMO=1 C=$A ours; t count FTLC_AUTO_MEMO=1 C=$A ours; t elem C=$P ours; t elemstd C=$P ours; done
cd $V; W=$o/hr; mkdir -p $W; for k in base off memo l4 l4s; do row $k; printf '#!/bin/bash\nexport %s; exec %s "$@"\n' "$E" $F >work/ccw/$k; chmod +x work/ccw/$k; done
W=$W $V/../baseline/repro/header-reuse/run.sh $V/work/ccw/{base,off,memo,l4,l4s} | sed "s#$V/work/ccw/##"
O=$o $V/../baseline/repro/include-cycle/run.sh $V/work/ccw/{base,memo,l4,l4s} | sed "s#$V/work/ccw/##"; O=$o repro/run.sh $V/work/ccw/{base,memo,l4,l4s}
