#!/bin/bash
# try.sh <core|widgets> <compiler> <tag> <ENV...>...: one run per ENV set (use commas between variables), key lines only
w=$1; F=$2; g=$3; shift 3; cd "$(dirname "$0")/.."
for e in "$@"; do n=$w-$g-$(echo $e | tr -dc 'A-Z0-9'); scripts/run.sh $w $F $n FTLC_MEMSTAT=1 ${e//,/ } | sed "s|^|$e: |"; grep -aE "^MEM (parsed|tokens freed|lowered|trees|optim)|reached from no|^TREE.*dispatch" raw/$n.txt | cut -c1-210; done
