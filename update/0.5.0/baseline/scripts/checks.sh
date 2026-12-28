#!/bin/bash
# checks.sh: every check of the 0.5.0 baseline, after the measured session. Results in raw/core, raw/fuzz190.txt, raw/tests, raw/start, raw/widgets-output.txt
cd "$(dirname "$0")/.."; V=$PWD; Q=$V/../..; mkdir -p raw/core work/core raw/tests
F=$V/work/base/build/ftlc
for r in new.1 old.1; do echo "## widgets-$r"; QT_QPA_PLATFORM=offscreen timeout 20 work/out/widgets-$r 2>/dev/null; echo "exit $?"; done >raw/widgets-output.txt; cat raw/widgets-output.txt
FTLC=$F flock $Q/bc/big.lock bash $Q/../ftlc-shim/tests/core19.sh $V/work/core/new >raw/core/new.txt 2>&1; echo "core19: $(grep -c ^SAME raw/core/new.txt) SAME, $(grep -c ^DIFF raw/core/new.txt) DIFF"
flock $Q/bc/big.lock python3 scripts/fuzz_templates.py 1000 1 $F $Q/../ftlc-0.5.0/ftlc >raw/fuzz190.txt 2>&1; cat raw/fuzz190.txt
scripts/start.sh new old; cmp work/start/new/shot/shot.png $V/../final/work/start/base/shot/shot.png && echo "first window: same file as the published 0.4.28 baseline's"
cmp work/start/new/shot/shot.png work/start/old/shot/shot.png && echo "first window: same file as today's 0.4.28 baseline's"
scripts/verify.sh new
