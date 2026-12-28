#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# core2.sh <variant>...: two of the QtCore tests per variant (they compile all of QtCore), peak 2.1 GB, one at a time
B=$(cd $(dirname $0)/..; pwd); for v in "$@"; do echo "== $v"; PAR=1 python3 $B/scripts/core.py $B/work/v/$v/build/ftlc.$v $B/work/c-$v ${T:-p_variant p_process}; done
