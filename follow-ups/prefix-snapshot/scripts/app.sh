#!/bin/bash
# app.sh <name> <prefix header or -> [jobs] [more options]: the application's main command with our compiler into forkbuild/instant/pf/app/<name>
# (a new name is a clean build of all 993 sources; the same name again rebuilds what changed). env: CMD, OBJS, CAP, NEED, NOPREFIX, FTLC_PREFIX...
H=$(cd "$(dirname "$0")" && pwd); P=<qt>/scratch/forkbuild/instant/pf; n=$1; pre=$2; j=${3:-24}; shift 3
mkdir -p $P/app; export CAP=${CAP:-17500M} NEED=${NEED:-12000}
# ic-<name>.txt: user-space instructions of the whole command (icount); count-<name>.txt: one line per forked compile (FTLC_COUNT)
export FTLC_COUNT=$P/w/count-$n${TAG:+-$TAG}.txt; rm -f $FTLC_COUNT
exec $H/idle.sh $H/run.sh app-$n${TAG:+-$TAG} <qt>/scratch/forkbuild/instant/bin/icount $P/w/ic-$n${TAG:+-$TAG}.txt python3 $P/bin/app_build.py $P/build/ftlc $P/app/$n ${OBJS:-<qt>/scratch/forkbuild/batch/app/objs-A--j24.2} $j $pre "$@"
