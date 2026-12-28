#!/bin/bash
# session.sh: the measured session, old (0.4.28 baseline) and new (0.5.0 baseline) in turn, two rounds each
cd "$(dirname "$0")"; for r in 1 2; do for w in widgets app; do for n in old new; do ./run.sh $w $r $n; done; done; done
