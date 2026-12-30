#!/bin/bash
# speed.sh: merge, settle, build the everything tree; prints the first compile errors
cd "$(dirname "$0")/.."; scripts/merge_speed.sh >/dev/null; python3 scripts/resolve_speed.py | grep -v "blocks$\|written$\|conflicts before" ; scripts/build.sh $PWD/work/everything 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -A${CTX:-7} "error" | head -${N:-60} | cut -c1-230; ls -la work/everything/build/ftlc 2>&1 | cut -c1-90
