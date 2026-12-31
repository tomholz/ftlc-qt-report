#!/bin/bash
# final.sh <issues|small|61|62>: one part of the checks (own work folders, so parts can run side by side): issue texts, blocker reproducers, small examples and generated programs with the final compilers
cd "$(dirname "$0")/.."; . scripts/sw.sh; Q=<qt>; W=$PWD/work; R=$Q/ftlc-0.5.10; row b510; B=$F; row e510; X=$F
case $1 in
issues)
python3 $Q/ftlc-shim/tools/check_issues.py $R/ftlc $B >raw/issues-final.txt 2>&1
(export $SW; python3 $Q/ftlc-shim/tools/check_issues.py $B $X) >raw/issues-final-on.txt 2>&1
bl(){ python3 ../stage/update/recheck.py --old-bin $R --old-src $W/clean --new-bin $1 --new-src $W/clean --out $W/$2 --steps blockers >/dev/null 2>&1; grep -E 'exit|timeout' $W/$2/RECHECK.md >raw/$2.txt; }
bl $(dirname $B) blockers-final-base; (export $SW; bl $(dirname $X) blockers-final-on)
;;
small)
{ for f in fuzz_static fuzz_noif0; do python3 scripts/$f.py 1000 1 "rel $R/ftlc" "base $B" "on $X $SW"; done; python3 scripts/fuzz_templates.py 1000 1 $R/ftlc; python3 scripts/fuzz_templates.py 1000 1 $B; env $SW python3 scripts/fuzz_templates.py 1000 1 $X; } 2>&1 | cut -c1-200 >raw/fuzz-final.txt
O=$W/ic bash ../v050base/repro/include-cycle/run.sh $B $X >raw/include-cycle.txt 2>&1
# the small examples of the 0.5.5 regressions and the file-order cases of 0.5.10, this time with the switches on too
{ echo "## released 0.5.10"; scripts/regs.sh $R/ftlc; echo "## baseline"; scripts/regs.sh $B; echo "## everything, switches off"; scripts/regs.sh $X; echo "## everything on"; env $SW scripts/regs.sh $X; } 2>&1 | sed "s#$Q#<qt>#g" >raw/bugs-final.txt
{ echo "## released 0.5.10"; scripts/cases.sh $R/ftlc; echo "## baseline"; scripts/cases.sh $B; echo "## everything on"; env $SW scripts/cases.sh $X; } >raw/cases-final.txt 2>&1
;;
61|62)
# the lesson of the #119 fix: programs that the release builds and a patched compiler does not must be 0
FO=../stage/update/0.5.5/fix119/scripts/fuzz_overload_files.py; rm -rf $W/fo-$1; mkdir -p raw
[ $1 = 61 ] && o=fuzz-overload-61.txt || { o=fuzz-overload-62-noC.txt; export NOC=1; }
ulimit -v 6000000; FZ=--kinds python3 $FO 5000 $1 $W/fo-$1 "rel $R/ftlc" "base $B" "on $X $SW" 2>&1 | cut -c1-240 >raw/$o;;
esac
echo FINAL $1 DONE
