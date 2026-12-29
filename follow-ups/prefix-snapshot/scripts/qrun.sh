#!/bin/bash
# qrun.sh <tree name> <prefix header or -> <jobs> <cpus> <tag> [options]: one edits.sh run on a quiet machine (repeat of the agent's
# scenarios by the main session); copies the in-box results to raw/edits/ed-<tree name>-<tag> and the run record to raw/fk-ed-<name>-<tag>.*
H=$(cd "$(dirname "$0")" && pwd); P=<qt>/scratch/forkbuild/instant/pf; n=$1; pre=$2; j=$3; cpus=$4; tag=$5; shift 5
CAP=${CAP:-10G} CPUS=$cpus IDLE=20 ${EDITS:-$H/edits.sh} $n $pre $j "$@" > /dev/null 2>$H/../raw/qrun-$n-$tag.err
rm -rf $H/../raw/edits/ed-$n-$tag; cp -a $P/w/ed-$n $H/../raw/edits/ed-$n-$tag
for x in json txt; do mv $H/../raw/fk-ed-$n.$x $H/../raw/fk-ed-$n-$tag.$x; done
cat $H/../raw/qrun-$n-$tag.err | tail -2; python3 -c "import json;d=json.load(open('$H/../raw/fk-ed-$n-$tag.json'));print({k:d[k] for k in ('rc','wall','cpu','memory_peak_GiB','oom_kill')})"
