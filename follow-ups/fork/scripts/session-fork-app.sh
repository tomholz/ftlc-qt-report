#!/bin/bash
# the application: the fork with five of our fixes (fk1), clean --separate builds with 24 and 12 jobs, next to our 0.5.0 compilers with one command. Two rounds
cd "$(dirname "$0")/.."; . scripts/app-env.sh; F1=$A/fk1/build/ftlc; export CAP=17500M NEED=18000
B="--bind $A/app/src <qt>/app/src"
for r in 1 2; do
  for j in 24 12; do
    scripts/idle.sh python3 scripts/fk.py app-obj-$j.$r python3 $A/app_objects.py $F1 $A/app/objs-$j.$r $j
    scripts/idle.sh python3 scripts/fk.py app-sep-$j.$r $B python3 $A/app_link.py $F1 $A/app/acq-$j.$r $A/app/objs-$j.$r $j; grep -a compiled raw/fk-app-sep-$j.$r.txt; done
  for c in l4 l4s base; do scripts/idle.sh scripts/one-command.sh a-$c-one.$r $c app; done
done; echo SESSION DONE
