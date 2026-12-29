#!/bin/bash
# accessibility off as well (unsupported by Qt), beside trim4, two runs; then objects of the C++ files in groups is part of sweep-t
cd "$(dirname "$0")"; until grep -q "UNITY DONE" ../raw/unity.log 2>/dev/null; do sleep 5; done
for i in 1 2; do for m in - n32; do F=<qt>/scratch/forkbuild/batch/tc/build/ftlc; [ $m = - ] && F=<qt>/scratch/forkbuild/batch/../agent/fk4/build/ftlc; ./try-trim.sh Z$m-acc.$i <qt>/scratch/forkbuild/batch/qt/t5- <qt>/scratch/forkbuild/batch/qt/trim5 $m 24 $F; ./try-trim.sh Z$m-trim.$i <qt>/scratch/forkbuild/batch/qt/t4- <qt>/scratch/forkbuild/batch/qt/trim4 $m 24 $F; done; done > ../raw/acc.log 2>&1; echo ACC DONE >> ../raw/acc.log
