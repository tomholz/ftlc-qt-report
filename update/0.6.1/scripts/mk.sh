#!/bin/bash
# mk.sh <from tree> <to tree>: patch from one tree's src to the other's, as `--- a/src/... +++ b/src/...` (apply with patch -p1 -F0)
W=$(cd "$(dirname "$0")/../work" && pwd); cd $W; rm -f a b; ln -s $1 a; ln -s $2 b; diff -ruN a/src b/src | grep -v '^diff -ruN' | sed -E 's/^((---|\+\+\+) \S+)\t.*/\1/'; rm -f a b
