#!/bin/bash
# the Widgets matrix, two rounds; each run holds both locks on an idle machine
cd "$(dirname "$0")/.."; I=scripts/idle.sh; P="python3 scripts/par.py"
for r in 1 2; do
  for c in base l4; do $I scripts/one-command.sh w-$c-one.$r $c widgets; done
  for c in base l4s rel; do $I $P w-$c-S-24.$r $c widgets S 0 24; $I $P w-$c-syntax-24.$r $c widgets syntax 0 24; done
  for k in 2 4 8 12; do for c in base l4; do $I $P w-$c-K$k.$r $c widgets S $k $((k+1)); done; done
  [ $r = 1 ] && for c in base l4; do $I $P w-$c-K1.$r $c widgets S 1 2; done
  $I $P w-base-S-12.$r base widgets S 0 12; $I $P w-l4s-K8.$r l4s widgets S 8 9
done; echo SESSION DONE
