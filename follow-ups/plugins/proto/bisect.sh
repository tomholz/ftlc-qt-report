#!/bin/bash
# bisect.sh: the seven namespace edits one at a time, everything-on compiler (row l4); work folder wb
. <qt>/scratch/report/v050all/scripts/sw.sh
D=<qt>/scratch/report/plugins; row l4
[ -d $D/wb ] || python3 <qt>/scratch/report/stage/kit/build_widgets.py --ftlc $D/../v050base/work/base/build/ftlc --qtbase $D/../kit/work/fresh/qtbase --work $D/wb --prepare-only > /dev/null
cd $D/wn/qtbase
for f in $(diff -rq . $D/w/qtbase | awk '{print $2}' | grep -v config.h); do
  n=$(basename $f .h); for o in $D/wb/objects-*; do [ -d $o ] && mv $o $D/work/old-objects-$n-$$; done; cp $f $D/wb/qtbase/$f; env $E $D/proto/run1.sh ns-$n $F $D/wb | grep -a "wall\|error:\|it prints" | cut -c1-200 | sed "s/^/$n: /" | head -4; cp $D/w/qtbase/$f $D/wb/qtbase/$f
done
