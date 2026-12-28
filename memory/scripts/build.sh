#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# build.sh <tree> <tag>: build a compiler from <tree>/src with released ftlc 0.4.28 (2 s)
QT=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}
cd "$1" && FTLC_NOCACHE=1 ${QT:?root folder of the Qt work}/ftlc-0.4.28/ftlc -std=c++23 -O3 ${DBG:+-g -fno-omit-frame-pointer} -w -Isrc -Ibuild/gen src/unity.cpp -static -o build/ftlc.$2
