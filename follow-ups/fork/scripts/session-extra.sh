#!/bin/bash
# the application, one process per file: number of workers, and what our front-end switches save inside a worker
cd "$(dirname "$0")/.."; I=scripts/idle.sh; P="python3 scripts/par.py"; export CAP=12G
for r in 1 2; do
  for c in base l4s l4s-nm; do $I $P x-$c-syntax-12.$r $c app syntax 0 12; done
  for j in 4 8; do $I $P x-base-S-$j.$r base app S 0 $j; done
  $I $P x-l4s-S-12.$r l4s app S 0 12; $I $P x-base-S-12.$r base app S 0 12
  for c in base l4 l4-nm; do $I $P x-$c-wK4.$r $c widgets S 4 5; done
done; echo SESSION DONE
