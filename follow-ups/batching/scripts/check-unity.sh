#!/bin/bash
# check-unity.sh <folder of unity files>: syntax-check each with the unchanged fork; prints those with errors
cd <qt>/scratch/forkbuild/batch/un; . <qt>/scratch/report/batch/scripts/app-env.sh; export BOX_RO="$RO"
ls $1/*.cpp | nice xargs -P 6 -I{} bash -c 'r=$(FTLC_JOBS=1 ../../box.sh python3 one-unity.py <qt>/scratch/forkbuild/agent/fk4/build/ftlc $PWD/{}); case "$r" in *"rc 0"*) ;; *) echo "{} $r";; esac'
echo "$1: $(ls $1/*.cpp | wc -l) checked"
