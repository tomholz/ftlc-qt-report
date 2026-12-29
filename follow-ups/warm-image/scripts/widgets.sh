#!/bin/bash
# widgets.sh <name> <step>...: the Widgets program with hello.cpp (a copy) as the tail. F= compiler, X= more switches
H=$(cd "$(dirname "$0")/.." && pwd); n=$1; shift
export F=${F:-$H/t/build/ftlc.w} E="$(cat $H/scripts/l4.env) $X" CAP=${CAP:-12G} REMAP="<qt>/scratch/cache/prog/main.cpp=$H/work/w/main.cpp" TAIL=${TAIL:-$H/work/w/main.cpp}
flock <qt>/scratch/bc/big.lock timeout 400 python3 $H/scripts/warm.py $n <qt>/scratch/cache/w6.json "$@"
