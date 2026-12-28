#!/bin/bash
# verify.sh <row>...: the app's own tests. Builds the test runner with the row's compiler and switches (raw/tests/<row>.1.txt), runs the 189 test commands
# through run2/tests.py (each in its own network namespace with only loopback, empty home, cleared environment); result in raw/tests/<row>.result.txt
H=$(cd "$(dirname "$0")/.." && pwd); Q=$H/../..
for n; do $H/scripts/run.sh tests 1 $n; p=$H/work/out/tests-$n.1; [ -x $p ] || { echo "$n: no program"; continue; }
  python3 $Q/run2/tests.py $p $H/work/tests-$n 2>&1 | sed "s#$(realpath $Q/../)#<qt>#g" >$H/raw/tests/$n.result.txt; echo "$n: $(head -5 $H/raw/tests/$n.result.txt)"; done
