#!/bin/bash
# session2.sh: second runs of the changes whose first run was within 10% of the baseline, with the baseline again at both ends
cd "$(dirname "$0")"; until grep -q 'SESSION DONE' ../raw/session.txt; do sleep 5; done
./run.sh app 3 base; ./run.sh app 2 memo ops arms lower init auto pack lazy coaw; ./run.sh app 4 base; echo SESSION2 DONE
