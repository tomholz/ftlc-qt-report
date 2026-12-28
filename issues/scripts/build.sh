#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# build.sh <tree>...: builds <tree>/build/ftlc from a changed copy of the 0.4.28 source with the released compiler
F=${QT_ROOT:?}/ftlc-0.4.28/ftlc; cd $(dirname $0)/../work/trees
for t in "$@"; do (cd $t; $F -std=c++23 -O3 src/tools/mkembed.cpp -o build/mkembed && build/mkembed src build/gen && $F -std=c++23 -O3 -Isrc -Ibuild/gen src/tools/mkimage.cpp -o build/mkimage && build/mkimage build/gen/libimage.bin build/gen/libimage_embed.cpp && FTLC_NOCACHE=1 $F -std=c++23 -O3 -w -Isrc -Ibuild/gen src/unity.cpp -static -o build/ftlc && echo $t $(build/ftlc --version)); done
