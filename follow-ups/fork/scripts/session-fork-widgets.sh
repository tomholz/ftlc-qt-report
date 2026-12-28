#!/bin/bash
# clean Widgets builds with the kit: the fork (separate with 24 and 12 jobs, whole program) next to our 0.5.0 compilers, two rounds
cd "$(dirname "$0")/.."; A=<qt>/scratch/forkbuild/agent; export CAP=${CAP:-14G} NEED=15000
K="python3 $A/kit/build_widgets.py --qtbase <qt>/scratch/report/kit/work/fresh/qtbase --work $A/w"
b(){ n=$1 c=$2 j=$3; scripts/idle.sh python3 scripts/fk.py $n $K --ftlc $A/bin/$c --name $n --jobs $j; grep -E 'object files|exit code|prints' raw/fk-$n.txt; }
for r in a b; do b sep24$r sep24$r 24; b sep12$r sep12$r 12; b l4-$r l4 12; b l4s-$r l4s 12; b base-$r base 12; b whole-$r whole 12; done; echo SESSION DONE
