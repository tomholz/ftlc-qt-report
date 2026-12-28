#!/bin/bash
# combined.sh: all header edits except the one in qplugin_p.h, with the header memo alone and with everything on, against plain sources, in turn
. <qt>/scratch/report/v050all/scripts/sw.sh
D=<qt>/scratch/report/plugins
while pgrep -f proto/bisect.sh >/dev/null; do sleep 2; done
cp $D/w/qtbase/src/corelib/plugin/qplugin_p.h $D/wq/qtbase/src/corelib/plugin/qplugin_p.h
for o in $D/wq/objects-*; do mv $o $D/work/old-wq-$$; done
for r in 1 2; do for x in base memo l4; do row $x; for w in w wq; do env $E $D/proto/run1.sh comb-$x-$w.$r $F $D/$w | grep -a "wall\|error:\|it prints" | cut -c1-200 | sed "s/^/$x $w $r: /"; done; done; done
