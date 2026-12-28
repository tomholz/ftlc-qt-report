#!/bin/bash
# the application matrix. Per-file runs: cap 14 GB on the sum; groups and the one-command build: 19500 MB
cd "$(dirname "$0")/.."; I=scripts/idle.sh; P="python3 scripts/par.py"
small(){ NEED=15000 CAP=14G $I "$@"; }; big(){ NEED=20000 CAP=19500M $I "$@"; }
[ -s raw/weights-app.json ] || { DEPS=1 small $P a-base-deps base app syntax 0 24; small $P a-base-S-24.0 base app S 0 24; python3 scripts/weights.py raw/a-base-S-24.0.json app; }
for r in 1 2; do
  for c in base rel l4s; do small $P a-$c-S-24.$r $c app S 0 24; small $P a-$c-syntax-24.$r $c app syntax 0 24; done
  for c in base l4; do big scripts/one-command.sh a-$c-one.$r $c app; done
  for k in 4 8 12; do for c in l4 base; do big $P a-$c-K$k.$r $c app S $k $((k+1)); done; done
  [ $r = 1 ] && big $P a-l4-K2.$r l4 app S 2 3
  small $P a-base-S-12.$r base app S 0 12
done; echo SESSION DONE
