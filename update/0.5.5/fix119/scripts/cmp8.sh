#!/bin/bash
cd "$(dirname "$0")/.."; P=$PWD/work
for s in 21 31 41 51; do python3 scripts/fuzz_overload_files.py 5000 $s work/fh-$s "rel <qt>/ftlc-0.5.5/ftlc" "alone6 $P/fin6/build/ftlc" "alone8 $P/fin8/build/ftlc" "base6 $P/rel6/baseline/build/ftlc" "base8 $P/rel8/baseline/build/ftlc"; done >raw/fuzz-6-8.txt 2>&1; echo CMP DONE >>raw/fuzz-6-8.txt
