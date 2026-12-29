#!/bin/bash
# edits2.sh <name> <prefix header or -> [jobs] [options]: forkbuild/instant/pf/bin/edits2.sh inside one box under one cgroup; output raw/fk-ed2-<name>.txt
H=$(cd "$(dirname "$0")" && pwd); P=<qt>/scratch/forkbuild/instant/pf; n=$1; pre=$2; j=${3:-24}; shift 3
export CAP=${CAP:-17500M} NEED=${NEED:-12000}
exec $H/idle.sh $H/run.sh ed2-$n bash $P/bin/edits2.sh $n $pre $j "$@"
