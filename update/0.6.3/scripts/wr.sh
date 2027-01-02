#!/bin/bash
# wr.sh <round> <row>...: rows of sw.sh through w.sh; log names <row>.<round>
cd "$(dirname "$0")/.."; . scripts/sw.sh; r=$1; shift
for n; do row $n || exit 1; echo "## $n.$r"; scripts/w.sh $n.$r $F $E; done
