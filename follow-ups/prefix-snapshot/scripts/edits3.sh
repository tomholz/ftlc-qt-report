#!/bin/bash
# edits3.sh (compiler from FT): <name> <prefix header or -> [jobs] [options]: forkbuild/instant/pf/bin/edits.sh inside one box under one cgroup (see there); output raw/fk-ed-<name>.txt
H=$(cd "$(dirname "$0")" && pwd); P=<qt>/scratch/forkbuild/instant/pf; n=$1; pre=$2; j=${3:-24}; shift 3
export CAP=${CAP:-17500M} NEED=${NEED:-12000}
exec $H/idle.sh $H/run.sh ed-$n bash $P/bin/edits3.sh $n $pre $j "$@"
