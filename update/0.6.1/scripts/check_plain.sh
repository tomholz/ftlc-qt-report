#!/bin/bash
# check_plain.sh <tree> <stripped reference>: the tree with the CUDA branch removed must be the merge of the stripped trees
cd "$(dirname "$0")/../work"; python3 ../scripts/strip_cuda.py $1/src plaincheck; diff -r -B plaincheck $2 && echo "$1 = $2"
