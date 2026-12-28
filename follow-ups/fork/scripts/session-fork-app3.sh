#!/bin/bash
# after the clean rounds: rebuilds, and a clean build with the fork's newest commit (fk2 = 13009c1 + the same patches + our pack-element change)
cd "$(dirname "$0")/.."; . scripts/app-env.sh; export CAP=17500M NEED=18000; B="--bind $A/app/src <qt>/app/src"
until grep -q 'SESSION DONE' raw/session-fork-app.log; do sleep 3; done
NEED=15000 scripts/idle.sh python3 scripts/warm_app.py $A/fk1/build/ftlc acq-24.2 $A/app/objs-24.2 wa
for r in 1 2; do scripts/idle.sh python3 scripts/fk.py app2-obj.$r python3 $A/app_objects.py $A/fk2/build/ftlc $A/app/objs-fk2.$r 24
 scripts/idle.sh python3 scripts/fk.py app2-sep.$r $B python3 $A/app_link.py $A/fk2/build/ftlc $A/app/acq-fk2.$r $A/app/objs-fk2.$r 24; grep -a -E 'compiled|error' raw/fk-app2-sep.$r.txt; done; echo SESSION DONE
