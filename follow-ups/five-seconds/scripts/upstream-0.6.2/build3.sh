#!/bin/bash
# build3.sh <tree>: docs/build.md of 0.6.2 without the runtime cache: stage1 by released 0.6.2, stage2 by stage1, stage3 by stage2, cmp 2 3
set -e; F=<qt>/ftlc-0.6.2/ftlc; export FTLC_NOCACHE=1; cd $1; mkdir -p build/gen
flags="-std=c++23 -O3 -w"
$F -std=c++23 -O3 -w src/tools/mkembed.cpp -o build/mkembed && build/mkembed src build/gen >/dev/null
$F -std=c++23 -O3 -w -Isrc -Ibuild/gen src/tools/mkimage.cpp -o build/mkimage
build/mkimage build/gen/libimage.bin build/gen/libimage_embed.cpp >/dev/null
$F $flags -Isrc -Ibuild/gen src/unity.cpp -static -o build/stage1
build/stage1 $flags -Isrc -Ibuild/gen src/unity.cpp -static -o build/stage2
build/stage2 $flags -Isrc -Ibuild/gen src/unity.cpp -static -o build/stage3
cmp build/stage2 build/stage3 && echo "stage2 == stage3"; build/stage2 --version
