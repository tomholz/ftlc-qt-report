#!/bin/bash
# build-gcc.sh <tree> <tag>: the same source built by g++ with shim/bits/new_allocator.h, which counts live heap bytes per element type
R=$(cd "$(dirname "$0")/.." && pwd); cd "$1" && { echo '#include <memory>'; echo 'HeapRec* heap_recs = nullptr;'; echo '#include "unity.cpp"'; } > build/tagged.$2.cpp
g++ -std=c++23 -O1 -w -fno-strict-aliasing -DFTLC_HEAPTAG -I$R/shim -Isrc -Ibuild/gen build/tagged.$2.cpp -o build/gcc.$2
