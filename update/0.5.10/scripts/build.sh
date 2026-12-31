#!/bin/bash
# build.sh <tree>...: generated files and compiler for each tree (<tree>/src -> <tree>/build/ftlc), with the released ftlc of the same version (F), as in ftlc's docs/build.md without the runtime cache
F=${F:-$(cd "$(dirname "$0")/../../../.." && pwd)/ftlc-0.5.10/ftlc}; export FTLC_NOCACHE=1; set -e
for t; do cd $t; mkdir -p build/gen
  $F -std=c++23 -O3 -w src/tools/mkembed.cpp -o build/mkembed; build/mkembed src build/gen >/dev/null
  $F -std=c++23 -O3 -w -Isrc -Ibuild/gen src/tools/mkimage.cpp -o build/mkimage; build/mkimage build/gen/libimage.bin build/gen/libimage_embed.cpp >/dev/null
  $F -std=c++23 -O3 -w -Isrc -Ibuild/gen src/unity.cpp -static -o build/ftlc; sha256sum $PWD/build/ftlc; cd - >/dev/null; done
