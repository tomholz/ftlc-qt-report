#!/bin/bash
# run-tests.sh <name>: the application's 189 test commands with batch/app/<name>, inside the box
cd "$(dirname "$0")"; Q=<qt>; export RO="$(ls -d $Q/scratch/onecmd-cache/*/wrap | tr '\n' ' ') $Q/scratch/run2"; . app-env.sh; O=$Q/scratch/forkbuild/batch/app
CAP=8G python3 fk.py a-$1-run python3 $Q/scratch/run2/tests.py $O/$1 $O/$1-out; head -c 2500 ../raw/fk-a-$1-run.txt
