#!/bin/bash
# control.sh: the file proto/on.cpp added to the program, compiler without plugins (the attribute is then ignored): does the program still work?
P=<qt>/scratch/report/plugins; cd $P
while pgrep -f proto/split.sh >/dev/null; do sleep 3; done
python3 proto/cmdrun.py control.1 $P/w/widgets-base.1.cmd.json <qt>/scratch/report/v050base/work/base/build/ftlc +$P/proto/on.cpp
