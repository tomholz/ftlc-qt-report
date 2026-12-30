#!/bin/bash
# r675.sh: the program of #675 (400 files, 20 classes each) with the released 0.5.5, 0.5.6 and 0.5.7: phases of one command without the cache, 12 CPUs
S=<tmp> rm -rf $S; mkdir -p $S; cd $S; python3 <qt>/scratch/report/stage/update/earlier/675-rebuild/gen.py p 400 20
for v in 0.5.5 0.5.6 0.5.7; do echo "## $v"; { /usr/bin/time -f "WALL %e s PEAK %M KB" env FTLC_NOCACHE=1 taskset -c 0-11 systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 <qt>/ftlc-$v/ftlc --time -std=c++20 -O3 -w p/*.cpp -o p/app; } 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E "lex|parse|lower|optimize|write|link|total|WALL" | cut -c1-120; ./p/app; echo "exit $?"; done
