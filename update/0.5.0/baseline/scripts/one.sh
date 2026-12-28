#!/bin/bash
# one.sh <compiler> <cmd.json> <out> <log> [VAR=value...]: one unmeasured build of the whole application under both locks, cap 19500 MB
H=$(cd "$(dirname "$0")/.." && pwd); Q=$H/../..; c=$1 j=$2 o=$3 l=$4; shift 4
CAP=19500M PIN=0-23 J=12 STAT=1 TAIL=200000 flock $Q/bc/big2.lock flock $Q/bc/big.lock timeout 900 env X=1 "$@" python3 $Q/bc/integrate/apprun.py $c $j $o >$l 2>&1
