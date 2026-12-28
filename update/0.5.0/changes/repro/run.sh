#!/bin/bash
# run.sh "<compiler> [SWITCH=1]"...: both examples with g++ and with each compiler, a.cpp first. guard-after-if0 must print 1 (each file has its own v), cycle-if0 2.
cd "$(dirname "$0")"; o=${O:-/tmp/v050-repro}; mkdir -p $o; export FTLC_NOCACHE=1
C=("$@"); for d in guard-after-if0 cycle-if0 option-static file-static file-type; do g++ -std=c++23 -pedantic-errors $d/*.cpp -o $o/g && echo "$d g++: $($o/g)"
for c in "${C[@]}"; do set -- $c; env X=1 ${@:2} $1 -std=c++23 -w $d/*.cpp -o $o/x 2>$o/log && echo "$d ${c##*/}: $($o/x)" || echo "$d ${c##*/}: $(grep -m1 -o 'error:.*' $o/log)"; done; done
