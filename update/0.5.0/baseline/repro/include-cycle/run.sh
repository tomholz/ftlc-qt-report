#!/bin/bash
# run.sh <compiler>...: must print 1. Each file has its own static n in q.h; a.cpp increments its own twice, b.cpp prints its own after one increment.
cd "$(dirname "$0")"; o=${O:-/tmp/include-cycle}; mkdir -p $o; export FTLC_NOCACHE=1
g++ -std=c++23 -pedantic-errors a.cpp b.cpp -o $o/g && echo "g++: $($o/g)"
for c; do $c -std=c++23 -w a.cpp b.cpp -o $o/x && echo "$c: $($o/x)"; done
