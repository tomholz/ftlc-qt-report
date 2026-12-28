#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# bench_all.sh: second run of the ftlc columns of the tables in the drafts (best and worst of 3, one compiler at a time)
R=$(cd $(dirname $0)/..; pwd); T=$R/work/trees; F=${FTLC:-ftlc}; W=$(mktemp -d ${TMPDIR:-/tmp}/bXXXX); export FTLC_NOCACHE=1
b(){ python3 $R/scripts/bench.py 3 "$@"; }; g(){ mkdir -p $W/$1; cd $W/$1; }
two(){ l=$1 t=$2; shift 2; b "$l released=$F $* && { [ ! -f a ] || ./a; }" "$l changed=$T/$t/build/ftlc $* && { [ ! -f a ] || ./a; }"; }
for n in 50 200 800; do g 73-$n; python3 $R/repro-73/gen.py $n >a.cpp; two "73 $n" coaw -std=c++20 -w -fsyntax-only a.cpp; done
for n in 100 200 400; do g 74-$n; python3 $R/repro-74/chain.py $n auto >a.cpp; two "74 chain $n" auto -std=c++20 a.cpp -o a; done
for n in 100 200 400; do g 75-$n; python3 $R/repro-75/gen.py $n builtin >a.cpp; two "75 $n" pack -std=c++20 a.cpp -o a; done
for n in 200 400 800; do g 76-$n; python3 $R/repro-76/gen.py $n $n; two "76 $n files" wide -std=c++20 -w 'f*.cpp' -o a; done
for n in 200 400; do g 77-$n; python3 $R/repro-77/gen.py $n $n; two "77 $n files" virt -std=c++20 'u*.cpp' -o a; two "77 $n files, last file" late2 -std=c++20 'u*.cpp' -o a; done
for n in 100 200 400; do g 78-$n; python3 $R/repro-78/gen.py $n "static int helper(int);"; b "78 $n=$F -std=c++20 *.cpp -o a && ./a"; done
for n in 750 1500 3000; do g 79-$n; python3 $R/repro-79/gen.py $n >a.cpp; two "79 $n" friend -std=c++20 -fsyntax-only a.cpp; done
for n in 1000 2000 4000; do g 80-$n; python3 $R/repro-80/gen.py $n >a.cpp; two "80 $n" enum -std=c++20 a.cpp -o a; done
for n in 10 40 160; do g 85-$n; python3 $R/repro-85/gen.py 20000 $n; b "85 depth $n=$F a.cpp b.cpp -o a && ./a"; done
