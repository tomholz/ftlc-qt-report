#!/bin/bash
# left.sh: the reduced programs in left/ with GCC, released 0.5.5, the old and the new compilers (exit codes of the compilers)
Q=<qt>; F=$Q/scratch/report/v055/fix119; export FTLC_NOCACHE=1
echo "program (files): GCC, released, old baseline, new part alone, new five, new baseline"
for d in $F/left/*; do cd $d; o=$(sed 's/ (.*//' order); for f in $o; do [ -e $f ] || printf 'int empty_%s(%s) { return 0; }\n' ${f%.*} $([ ${f##*.} = c ] && echo void) >$f; done; r=
for c in "g++ -pedantic-errors" $Q/ftlc-0.5.5/ftlc $F/../verify/c55/baseline/build/ftlc $F/bin/ftlc-119only $F/bin/ftlc-five $F/bin/ftlc-baseline; do $c -w $o -o $F/work/y.out >/dev/null 2>&1; r="$r $?"; done; echo "${d##*/} ($o):$r"; done
