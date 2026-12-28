#!/bin/bash
# outputs.sh: run every Widgets program of raw/bin offscreen and compare what it prints with the baseline's; identical files are run once
P=$(cd "$(dirname "$0")/.." && pwd); cd $P/raw/bin; declare -A S
r(){ QT_QPA_PLATFORM=offscreen timeout 20 ./$1 2>&1; echo "rc $?"; }
B=$(r base.1); echo "baseline prints: $(tr '\n' '|' <<<"$B")"
for f in *; do h=$(sha256sum <$f | cut -c1-8); if [ -z "${S[$h]}" ]; then [ "$(r $f)" = "$B" ] && S[$h]=same || S[$h]=DIFFERENT; fi; echo "$f $h ${S[$h]}"; done
