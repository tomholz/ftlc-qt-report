#!/bin/bash
# chain.sh: after compare.sh: what a compiler with plugins costs when no plugin is used, and what the whole-program view costs
P=<qt>/scratch/report/plugins; cd $P
while pgrep -f proto/compare.sh >/dev/null; do sleep 3; done
B=<qt>/scratch/report/v050base/work/base/build/ftlc
for r in 1 2; do
python3 proto/cmdrun.py idle.$r $P/w/widgets-base.1.cmd.json $P/work/bp/build/ftlc
python3 proto/cmdrun.py view.$r $P/w/widgets-base.1.cmd.json $P/work/bp/build/ftlc +$P/proto/on.cpp
python3 proto/cmdrun.py plain.$r $P/w/widgets-base.1.cmd.json $B
done
