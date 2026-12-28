#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
B=$(cd $(dirname $0)/..; pwd); cd $B; N=40 ${QT_ROOT:?}/scratch/bc/slot python3 scripts/qtrevert.py widgets ${QT_ROOT:?}/scratch/ftlcfix28/build/ftlc.p28 "$@"
