#!/bin/bash
# the application, second part: one command, groups, and the repeats of the per-file rows
cd "$(dirname "$0")/.."; I=scripts/idle.sh; P="python3 scripts/par.py"
small(){ NEED=15000 CAP=14G $I "$@"; }; big(){ NEED=18000 CAP=17500M $I "$@"; }
for r in 1 2; do
  for c in base l4; do big scripts/one-command.sh a-$c-one.$r $c app; done
  for k in 4 8 12; do small $P a-l4-K$k.$r l4 app S $k $((k+1)); done
  for k in 8 12; do big $P a-base-K$k.$r base app S $k $((k+1)); done
  [ $r = 2 ] && for c in base rel l4s; do small $P a-$c-S-24.$r $c app S 0 24; small $P a-$c-syntax-24.$r $c app syntax 0 24; done
  :
done; echo SESSION DONE
