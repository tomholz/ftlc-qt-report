#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# build.sh <src-dir> <out> : compiler with symbols, line numbers and frame pointers (for profiling)
P=$(cd "$(dirname "$0")/.."; pwd); cd $P/$1 && FTLC_SYMS=1 FTLC_NOCACHE=1 ${FTLC:-${QT_ROOT:?}/ftlc-0.4.28/ftlc} -std=c++23 -O3 -g -fno-omit-frame-pointer -w -Isrc -Ibuild/gen src/unity.cpp -static -o $P/bin/$2
