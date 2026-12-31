#!/bin/bash
# local.sh <folder of examples>: each example (a.cpp b.cpp) with g++, released 0.5.7 and 0.5.9, the baseline, and everything on with and without the 0.5.8 rule for local classes
H=$(cd "$(dirname "$0")/.." && pwd); . $H/scripts/sw.sh; export FTLC_NOCACHE=1; P=$(mktemp -u -p <tmp>
one(){ rm -f $P; r=$("$@" a.cpp b.cpp -o $P 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -m1 error: | sed 's/.*error: //' | cut -c1-60); [ -x $P ] && { $P; r=$?; }; rm -f $P; printf ' %s |' "$r"; }
echo "| example | g++ | 0.5.9 | 0.5.10 | baseline | everything, switches off | everything on |"; echo "|---|---|---|---|---|---|---|"
for d in $1/*/; do cd $d; printf '| %s |' $(basename $d); one g++ -std=c++23; one $H/../../../ftlc-0.5.9/ftlc -w; one $H/../../../ftlc-0.5.10/ftlc -w; one $H/work/baseline/build/ftlc -w; row off510; one $F -w; row e510; one env $E $F -w; echo; cd - >/dev/null; done
