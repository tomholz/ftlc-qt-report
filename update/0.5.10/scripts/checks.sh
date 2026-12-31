#!/bin/bash
# checks.sh: all untimed checks. The generators and small examples run side by side under one 13 GB limit; the parts that need much memory follow one by one.
cd "$(dirname "$0")/.."; t(){ local s=$SECONDS; "$@"; echo "[$((SECONDS-s)) s] $*"; }
if [ "$1" = fuzz ]; then for p in 61 62 small; do t scripts/final.sh $p & done; wait; exit; fi
t systemd-run --user --scope -q -p MemoryMax=13G -p MemorySwapMax=0 scripts/checks.sh fuzz
t scripts/final.sh issues; t scripts/core.sh b510 e510; t scripts/two-out.sh > raw/two-out.txt 2>&1; cat raw/two-out.txt; echo CHECKS DONE
