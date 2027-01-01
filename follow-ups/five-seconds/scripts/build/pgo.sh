#!/bin/bash
# pgo.sh <tree> <train script>: build/ftlc.pgo in <tree>: the fork's compiler built by released ftlc 0.5.1 with --pgo-train on the training compiles
set -e; cd <qt>/scratch/forkbuild/quest5/$1; export FTLC_NOCACHE=1
<qt>/ftlc-0.5.1/ftlc -std=c++23 -DFTL_ARCH_X64 -DFTL_OS_LINUX -Isrc -Ibuild/gen -O3 --pgo-train="$2 {exe}" src/unity.cpp -o build/ftlc.pgo${3:-}
build/ftlc.pgo${3:-} --version
