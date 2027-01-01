#!/bin/bash
# cuda-examples.sh: the small examples of #1670 to #1673 and #1999 with g++, released ftlc and released ftlc-cuda 0.6.1
Q=<qt>; N=$Q/ftlc-0.6.1/ftlc C=$Q/scratch/dl-0.6.1/cuda/ftlc R=$Q/scratch/report/stage/update/0.5.7/regressions; export FTLC_NOCACHE=1; P=$(mktemp -d)
one(){ r=$("$@" a.cpp b.cpp -o $P/x 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -m1 error: | sed 's/.*error: //' | cut -c1-80); [ -x $P/x ] && { $P/x >/dev/null; r="exit $?"; }; rm -f $P/x; echo "$r"; }
mkdir $P/1999; cd $P/1999; printf '#pragma once\ninline int f(int);\n' > decl.h; printf '#pragma once\n#include "decl.h"\nstatic int g(int x) { auto l = [x] { return x; }; return l(); }\nint f(int x) { return x + 1; }\n' > h.h
printf '#include "h.h"\nint fa() { return f(1); }\n' > a.cpp; printf '#include "h.h"\nint fa();\nint main() { return f(2) + fa(); }\n' > b.cpp
echo "| issue | g++ | ftlc | ftlc-cuda |"; echo "|---|---|---|---|"
for x in "1670 $R/member-body-unnamed-namespace" "1671 $R/static-function-as-template-argument" "1672 $R/template-named-like-library" "1673 $R/using-declaration-unnamed-namespace" "1999 $P/1999"; do set -- $x; cd $2; echo "| #$1 | $(one g++ -std=c++23 -w) | $(one $N -w) | $(one $C -w) |"; done; rm -rf $P
