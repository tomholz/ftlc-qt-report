#!/bin/bash
# checks.sh: every check of everything on (l4) and everything on except delayed bodies (l4s), and that all switches off changes nothing. Results in raw/
cd "$(dirname "$0")/.."; V=$PWD; Q=$V/../..; mkdir -p raw/core raw/tests raw/start; . scripts/sw.sh; . /dev/null
row base; B=$F; row l4; F4="$F $E"; row l4s; FS="$F $E"; row memo; FM="$F $E"; row off; FO=$F
scripts/reuse.sh "baseline $B" "memo $FM" "everything $F4" "no-delay $FS" >raw/reuse.txt; echo "reuse: $(grep -c 'memo WRONG\|everything WRONG\|no-delay WRONG' raw/reuse.txt) lines wrong with ours, $(grep -c 'baseline WRONG' raw/reuse.txt) with the baseline"
for s in 1 2 3; do python3 scripts/fuzz_static.py 1000 $s "released $Q/../ftlc-0.5.0/ftlc" "baseline $B" "off $FO" "memo $FM" "everything $F4" "no-delay $FS"; done >raw/fuzz-static.txt 2>&1; cut -c1-60 raw/fuzz-static.txt
mkdir -p work/ccw; w(){ n=$1; shift; f=$1; shift; printf '#!/bin/bash\nexport %s; exec %s "$@"\n' "$*" $f >work/ccw/$n; chmod +x work/ccw/$n; }
w memo $FM; w everything $F4; w no-delay $FS; w baseline $B X=1
python3 scripts/fuzz_templates.py 1000 1 work/ccw/baseline work/ccw/memo work/ccw/everything work/ccw/no-delay >raw/fuzz190.txt 2>&1; cat raw/fuzz190.txt
scripts/traps.sh >raw/traps.txt 2>&1; grep -c . raw/traps.txt; grep DIFFERENT raw/traps.txt; for k in everything no-delay baseline; do echo "$k: same $(grep -c " $k:same\( \|$\)" raw/traps.txt), other order $(grep -c "$k:same-lines-other" raw/traps.txt), different $(grep -c "$k:DIFF" raw/traps.txt)"; done
