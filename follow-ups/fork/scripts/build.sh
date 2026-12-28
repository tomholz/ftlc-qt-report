#!/bin/bash
# build.sh: the commands of the fork's docs/build.md for x64 Linux with CXX = released ftlc 0.5.1; run inside box.sh, from the folder that has src/
set -e
cxx=<qt>/ftlc-0.5.1/ftlc; export FTLC_NOCACHE=1
mkdir -p build/gen
flags=(-std=c++23 -DFTL_ARCH_X64 -DFTL_OS_LINUX -Isrc -Ibuild/gen)
"$cxx" "${flags[@]}" -O0 src/tools/mkembed.cpp -o build/mkembed
build/mkembed src build/gen x64-linux
"$cxx" "${flags[@]}" -O0 src/tools/mkimage.cpp -o build/mkimage
build/mkimage build/gen/libimage.bin build/gen/libimage_embed.cpp
"$cxx" "${flags[@]}" -O3 src/unity.cpp -o build/ftlc
build/ftlc --version
