#!/bin/bash
# run_all.sh <1|2|3|4>: every run behind the tables of README.md, twice each; one JSON line per run in raw/finding<N>.jsonl.
# Needs: STOCK (ftlc 0.4.28). Optional: LEVERS (our patched compiler), FIXED, TRIAL2 (stock + auto-memo.patch), TRIAL2B (stock +
# pack-element.patch), GLAZE (glaze's include folder), GTRIAL and GTRIALB (LEVERS + the first patch, + both), LOCK (see turn).
cd "$(dirname "$0")"; R=$PWD; W=${WORK:-$(mktemp -d)}; mkdir -p $W; export OUT=$R/raw/finding$1.jsonl CAP=${CAP:-8G} TMO=${TMO:-300}
b(){ for rep in 1 2; do python3 $R/bench.py "$@" >/dev/null; done; }
O="-std=c++20 -O3 -w"
# turn: if LOCK names a lock file, wait for it, so that the runs of one group are not disturbed by other work
turn(){ [ -z "$LOCK" ] || { exec 9>&-; exec 9>"$LOCK"; flock 9; }; }
case $1 in
1) for a in "plain 20 20" "static 20 20" "noguard 20 20" "c 20 20" "std 20 20" "order 200 10" "cycle 200 10"; do set -- $a; turn
     for n in 100 200 400; do d=$W/h-$1-$n; python3 1-repeated-headers/gen.py $d $1 $n $2 $3; l="$1 $n $2 $3"
       b "$l" $STOCK $d $O; [ $n = 400 ] || b "$l" g++24 $d $O
       if [ -n "$LEVERS" ]; then b "$l" $LEVERS $d $O; FTLC_HDRMEMO=1 b "$l" $LEVERS $d $O; fi
     done; done
   for m in plain static; do turn; b "$m 200 20 20" g++1 $W/h-$m-200 $O; done;;
2) for a in "20 100" "40 100" "80 100" "40 400" "20 100 size_t" "40 100 size_t" "80 100 size_t"; do turn; python3 2-auto-variable-template/count.py $a > $W/count.cpp
     b "count $a" $STOCK $W/count.cpp -std=c++23 -w; b "count $a" g++ $W/count.cpp -std=c++23 -w
     if [ -n "$TRIAL2" ]; then b "count $a" $TRIAL2 $W/count.cpp -std=c++23 -w; FTLC_AUTO_MEMO=1 b "count $a" $TRIAL2 $W/count.cpp -std=c++23 -w; fi; done
   for a in "100 builtin" "200 builtin" "400 builtin" "100 std" "200 std" "400 std"; do turn; python3 2-auto-variable-template/pack_element.py $a > $W/pack.cpp
     b "pack $a" $STOCK $W/pack.cpp -std=c++23 -w; [ -z "$TRIAL2B" ] || b "pack $a" $TRIAL2B $W/pack.cpp -std=c++23 -w; b "pack $a" g++ $W/pack.cpp -std=c++23 -w; done
   [ -z "$GLAZE" ] || for a in "1 20 26" "1 40 26" "1 80 26" "1 80 1" "1 80 0" "2 80 26" "12 20 4" "24 20 4"; do turn; python3 2-auto-variable-template/with_glaze.py $a > $W/glaze.cpp
     G="-std=c++23 -w -I$GLAZE"; b "glaze $a" $GTRIAL $W/glaze.cpp $G; FTLC_AUTO_MEMO=1 b "glaze $a" $GTRIAL $W/glaze.cpp $G; FTLC_AUTO_MEMO=1 b "glaze $a" $GTRIALB $W/glaze.cpp $G
     b "glaze $a" $GTRIAL $W/glaze.cpp $G -DGLZ_DISABLE_TYPE_PACK_ELEMENT; b "glaze $a" g++ $W/glaze.cpp $G; done;;
3) for u in "" unused; do turn; for n in 40 80 160; do d=$W/p$u-$n; python3 3-peak-memory/gen.py $d $n 100 $u; l="peak $n 100 $u"
     b "$l" $STOCK $d $O; [ $n = 160 ] || b "$l" g++24 $d $O
     if [ -n "$LEVERS" ]; then FTLC_MEMLOG=1 b "$l" $LEVERS $d $O; FTLC_MEMLOG=1 FTLC_LAZYALL=3 b "$l" $LEVERS $d $O; fi; done; done;;
4) for m in direct pointer virtual; do turn; for a in "4000 1" "16000 1" "64000 1" "16000 100" "16000 400" "16000 1600"; do set -- $a; d=$W/d-$m-$1-$2
     python3 4-dispatchers/gen.py $d $m $1 $2; l="$m $1 $2"
     b "$l" $STOCK $d $O; [ $1 = 64000 ] || b "$l" g++24 $d $O; [ -z "$FIXED" ] || b "$l" $FIXED $d $O; done; done;;
esac
[ "$1" = 2 ] || [ "$1" = 2b ] || exit 0
export OUT=$R/raw/finding2.jsonl
turn; for a in "100 4000" "200 4000" "400 4000" "400 4000 int"; do python3 2-auto-variable-template/chain.py $a > $W/chain.cpp
  b "chain $a" $STOCK $W/chain.cpp -std=c++23 -w; [ -z "$TRIAL2" ] || FTLC_AUTO_MEMO=1 b "chain $a" $TRIAL2 $W/chain.cpp -std=c++23 -w; b "chain $a" g++ $W/chain.cpp -std=c++23 -w; done
