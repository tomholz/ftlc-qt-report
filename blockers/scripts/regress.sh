#!/bin/bash
# regress.sh <compiler>...: the valid program that "fixed" rejects; F=<files> if they are not a.cpp b.cpp
D=${D:-$(cd $(dirname $0)/../../reproducers/extra/fixes-regression; pwd)}; W=$(mktemp -d); cd $D
for c in "$@"; do FTLC_NOCACHE=1 $c -w -std=c++23 ${F:-$(ls *.cpp)} -o $W/x >$W/log 2>&1; r=$?; [ $r = 0 ] && { $W/x >$W/o; r="runs:$? $(head -c 60 $W/o|tr '\n' ' ')"; }; echo "$(basename $c): $r $(sed 's/\x1b\[[0-9;]*m//g' $W/log | grep -m1 error: | cut -c1-170)"; done
