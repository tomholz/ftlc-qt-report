#!/bin/bash
# light.sh: small examples, issue texts, the new generator and the three existing ones with the final compilers
Q=<qt>; H=$Q/scratch/report/v055; V=$H/fix119; cd $V; . $H/scripts/sw.sh; export FTLC_NOCACHE=1
R=$Q/ftlc-0.5.5/ftlc; OP=$H/reduce2/x119/build/ftlc; OB=$H/verify/c55/baseline/build/ftlc; B=$V/bin/ftlc-baseline
scripts/ex.sh $R $OP $V/bin/ftlc-119only $V/bin/ftlc-five $B $V/bin/ftlc-everything g++ >raw/examples.txt; (export $SW; scripts/ex.sh $V/bin/ftlc-everything) | sed 's/ |/ (switches on) |/' >>raw/examples.txt
python3 $Q/ftlc-shim/tools/check_issues.py $OB $B >raw/issues-oldbase-newbase.txt 2>&1
(export $SW; python3 $Q/ftlc-shim/tools/check_issues.py $B $V/bin/ftlc-everything) >raw/issues-newbase-on.txt 2>&1
six=("rel $R" "oldpart $OP" "newpart $V/bin/ftlc-119only" "oldbase $OB" "newfive $V/bin/ftlc-five" "newbase $B" "on $V/bin/ftlc-everything $SW")
FZ=--kinds python3 scripts/fuzz_overload_files.py 1500 1 work/fi-1 "${six[@]}" >raw/gen-seed1.txt 2>&1
unset "six[6]"  # switches on: seed 1 only (programs that do not finish take 20 s each)
FZ=--kinds python3 scripts/fuzz_overload_files.py 10000 2 work/fi-2 "${six[@]}" >raw/gen-seed2.txt 2>&1
NOC=1 FZ=--kinds python3 scripts/fuzz_overload_files.py 10000 3 work/fi-3 "${six[@]}" >raw/gen-seed3-noC.txt 2>&1
{ for f in fuzz_static fuzz_noif0; do python3 scripts/$f.py 1000 1 "rel $R" "oldbase $OB" "newbase $B" "on $V/bin/ftlc-everything $SW"; done; for c in $R $OB $B; do python3 scripts/fuzz_templates.py 1000 1 $c; done; env $SW python3 scripts/fuzz_templates.py 1000 1 $V/bin/ftlc-everything; } 2>&1 | cut -c1-200 >raw/fuzz-existing.txt
echo LIGHT DONE
