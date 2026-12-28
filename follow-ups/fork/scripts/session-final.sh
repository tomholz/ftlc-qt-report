#!/bin/bash
# headline application builds with the corrected patch set (five + #169): fk1b = fe1f8bc based, fk2b = 13009c1 based + our pack-element change; then rebuilds, tests with fk2b
cd "$(dirname "$0")/.."; export RO="$(ls -d <qt>/scratch/onecmd-cache/*/wrap | tr '\n' ' ') <qt>/scratch/run2"; . scripts/app-env.sh; B="--bind $A/app/src <qt>/app/src"
for r in 1 2; do for k in 1 2; do F=$A/fk${k}b/build/ftlc
 CAP=14G NEED=15000 scripts/idle.sh python3 scripts/fk.py final$k-obj.$r python3 $A/app_objects.py $F $A/app/objs-f$k.$r 24
 CAP=17500M NEED=18000 scripts/idle.sh python3 scripts/fk.py final$k-sep.$r $B python3 $A/app_link.py $F $A/app/acq-f$k.$r $A/app/objs-f$k.$r 24; grep -a -E 'compiled|error' raw/fk-final$k-sep.$r.txt; done; done
CAP=17500M NEED=15000 scripts/idle.sh python3 scripts/warm_app.py $A/fk2b/build/ftlc acq-f2.2 $A/app/objs-f2.2 wf
F=$A/fk2b/build/ftlc
OBJECTS=$A/objects-tests.json CAP=14G NEED=15000 scripts/idle.sh python3 scripts/fk.py tests4-obj python3 $A/app_objects.py $F $A/app/objs-tests-2b 24
CMD=$A/tests-cmd.json CAP=18500M NEED=18800 scripts/idle.sh python3 scripts/fk.py tests4-sep python3 $A/app_link.py $F $A/app/acq_tests4 $A/app/objs-tests-2b 24
CAP=8G python3 scripts/fk.py tests4-run python3 <qt>/scratch/run2/tests.py $A/app/acq_tests4 $A/tests-out4; head -8 raw/fk-tests4-run.txt; echo SESSION DONE
