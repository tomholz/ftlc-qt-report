#!/bin/bash
# session.sh: the measured session. App: ladder twice, each change alone once in between. Widgets the same.
cd "$(dirname "$0")"; L="base l1 l2 l3 l4 l4s old4"; S="memo ops coaw arms lower init auto pack lazy off"
./run.sh app 1 $L oldbase; ./run.sh app 1 $S; ./run.sh app 2 $L
./run.sh widgets 1 $L oldbase; ./run.sh widgets 1 $S access xarms wide link hidden; ./run.sh widgets 2 $L
echo SESSION DONE
