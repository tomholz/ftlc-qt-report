#!/bin/bash
# stage2plain.sh <tree>: released 0.5.1 builds the tree's compiler (build/ftlc.s1), which builds the tree again (build/ftlc): that one runs on the tree's own runtime. No --pgo-train: the fork's instrumented build of itself crashes.
set -e; cd <qt>/scratch/forkbuild/quest5/$1; export FTLC_NOCACHE=1; mkdir -p build/gen
flags="-std=c++23 -DFTL_ARCH_X64 -DFTL_OS_LINUX -Isrc -Ibuild/gen"; cxx=<qt>/ftlc-0.5.1/ftlc
$cxx $flags -O0 src/tools/mkembed.cpp -o build/mkembed; build/mkembed src build/gen x64-linux
$cxx $flags -O0 src/tools/mkimage.cpp -o build/mkimage; build/mkimage build/gen/libimage.bin build/gen/libimage_embed.cpp
$cxx $flags -O3 src/unity.cpp -o build/ftlc.s1
build/ftlc.s1 $flags -O3 src/unity.cpp -o build/ftlc; build/ftlc --version
