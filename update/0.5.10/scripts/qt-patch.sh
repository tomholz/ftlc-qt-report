#!/bin/bash
# qt-patch.sh: rows with the kit's optional Qt patch (qtbase-6.12.1-fewer-rereads.patch), two rounds, each beside the same compiler without it; then the application with the baseline and its tests
cd "$(dirname "$0")/.."; H=$PWD; . scripts/sw.sh; QE=$H/../qtedits; S=$H/../..; mkdir -p raw/kit
w(){ row $1; flock $S/bc/big.lock env X=1 $E python3 ../stage/kit/build_widgets.py --ftlc $F --qtbase ../kit/work/fresh/qtbase --work $H/work/$4 --name $2 $3 --wrap "systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7" > raw/kit/$2.txt 2>&1; echo "$2: $(grep -E 'exit code' raw/kit/$2.txt) $(grep -c 'as expected' raw/kit/$2.txt)"; }
for r in 1 2; do w b510 qpp-b510.$r "" wk; w b510 qpb510.$r --qt-fewer-rereads wkq; w e510 qpp-e510.$r "" wk; w e510 qpe510.$r --qt-fewer-rereads wkq; done
python3 ../stage/kit/build_widgets.py --ftlc $F --qtbase ../kit/work/fresh/qtbase --work work/wkq --prepare-only | tail -1; echo "mixed folder refused: $?"
app(){ o=raw/$1/$3.txt; row $2; echo "row $2 with the optional Qt patch; switches: $E" > $o; flock $S/bc/big.lock $QE/ns.sh env CAP=16000M PIN=0-23 J=12 STAT=1 TAIL=200000 $E python3 $S/bc/integrate/apprun.py $F $QE/work/$1.json $H/work/out/$1-$3 >> $o 2>&1; echo "after: load $(cut -d' ' -f1 /proc/loadavg)" >> $o; python3 scripts/sum.py $o; }
app app b510 qpb510.1; scripts/run.sh app y1 e510; app app e510 qp510.y1; app app b510 qpb510.2
app tests b510 qpb510.1; python3 $S/run2/tests.py $H/work/out/tests-qpb510.1 $H/work/tests-qpb510 2>&1 | sed "s#<qt>#<qt>#g" > raw/tests/qpb510.result.txt; echo "tests qpb510: $(head -2 raw/tests/qpb510.result.txt)"; echo QTPATCH DONE
