#!/bin/bash
# the application's own tests (189 commands of one program), built with fk1 --separate and run inside the box
cd "$(dirname "$0")/.."; Q=<qt>; export RO="$(ls -d $Q/scratch/onecmd-cache/*/wrap | tr '\n' ' ') $Q/scratch/run2"; . scripts/app-env.sh; F=$A/fk1/build/ftlc; export CAP=17500M NEED=18000
OBJECTS=$A/objects-tests.json scripts/idle.sh python3 scripts/fk.py tests-obj python3 $A/app_objects.py $F $A/app/objs-tests2 24
CMD=$A/tests-cmd.json scripts/idle.sh python3 scripts/fk.py tests-sep python3 $A/app_link.py $F $A/app/acq_tests $A/app/objs-tests2 24; grep -a -E 'compiled|error' raw/fk-tests-sep.txt
CAP=8G NEED=9000 python3 scripts/fk.py tests-run python3 $Q/scratch/run2/tests.py $A/app/acq_tests $A/tests-out; head -c 3000 raw/fk-tests-run.txt; echo SESSION DONE
