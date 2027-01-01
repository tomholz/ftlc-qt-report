#!/bin/bash
# fb.sh <tree under forkbuild/quest5>: build the fork's compiler in that tree (build/ftlc) inside the no-network box, on E-cores under a cap, with released 0.5.1
H=$(cd "$(dirname "$0")/.." && pwd); . $H/scripts/fenv.sh; cd $W/$1 || exit 1
if [ -d build/gen ]; then CAP=6G $H/scripts/lim $B/box.sh bash -c 'set -e; export FTLC_NOCACHE=1; <qt>/ftlc-0.5.1/ftlc -std=c++23 -DFTL_ARCH_X64 -DFTL_OS_LINUX -Isrc -Ibuild/gen -O3 '"$FBX"' src/unity.cpp -o build/ftlc${FBO} && build/ftlc${FBO} --version'
else CAP=6G $H/scripts/lim $B/box.sh bash $B/build.sh; fi
