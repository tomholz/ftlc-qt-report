#!/bin/bash
# one.sh <name>: the application with our one-command compiler, everything on (row l4), 24 CPUs, 12 back-end threads, cap 17500 MB
H=$(cd "$(dirname "$0")/.." && pwd); Q=$H/../..; . $Q/report/v050all/scripts/sw.sh; row ${ROW:-l4}; H=$(cd "$(dirname "$0")/.." && pwd); mkdir -p $H/work
C=${CMD:-$Q/app-cmd.json}
NEED=18000 $H/scripts/idle.sh env CAP=17500M PIN=0-23 J=12 TAIL=200000 $E python3 $Q/bc/integrate/apprun.py $F $C $H/work/$1.bin 2>&1 | grep -v UNDEF >$H/raw/$1.txt; echo "ONE $1 $(grep -a WALL $H/raw/$1.txt) $(grep -a '^rc' $H/raw/$1.txt)"
