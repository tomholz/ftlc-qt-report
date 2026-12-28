#!/bin/bash
# run.sh <compiler>...: time and peak memory of both cases with each compiler
cd "$(dirname "$0")"; w=${W:-/tmp/header-reuse}; python3 gen.py ${N:-200} ${M:-2000} $w; export FTLC_NOCACHE=1
for k in plain static; do for c; do printf '%s %s: ' $k "$c"; /usr/bin/time -f '%e s, %M KB' $c -std=c++20 -O1 -w $w/$k/*.cpp -o $w/$k/a.out 2>&1 | tail -1; $w/$k/a.out; done; done
