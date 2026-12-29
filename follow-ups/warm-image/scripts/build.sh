#!/bin/bash
# build.sh <tree>: only the compiler (generated files are copied from the everything-on tree)
cd $1 && FTLC_NOCACHE=1 <qt>/ftlc-0.5.0/ftlc -std=c++23 -O3 -w -Isrc -Ibuild/gen src/unity.cpp -static -o build/ftlc.${2:-w} && ls -l build/ftlc.${2:-w}
