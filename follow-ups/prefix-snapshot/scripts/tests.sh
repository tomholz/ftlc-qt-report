#!/bin/bash
# tests.sh <name>: the application's 189 test commands with forkbuild/instant/pf/app/<name> (a build of tests-cmd-O3.json), inside the box
H=$(cd "$(dirname "$0")" && pwd); Q=<qt>; export RO="$(ls -d $Q/scratch/onecmd-cache/*/wrap | tr '\n' ' ') $Q/scratch/run2"; . $H/app-env.sh; O=$Q/scratch/forkbuild/instant/pf/app
CAP=8G python3 $H/fk.py tests-$1 python3 $Q/scratch/run2/tests.py $O/$1 $O/$1-out; head -c 2500 $H/../raw/fk-tests-$1.txt
