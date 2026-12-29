#!/bin/bash
# masked.sh <program folder> <name>: shrinks a program that released 0.5.5 gets right and the new baseline (NB) gets wrong, then removes the lines of file-local templates and asks released again
Q=<qt>; F=$Q/scratch/report/v055/fix119; NB=${NB:-$F/work/rel6/baseline/build/ftlc}; export FTLC_NOCACHE=1; cd $F
python3 scripts/shrink.py $1 red/$2 $Q/ftlc-0.5.5/ftlc $NB | grep -v 'extern "C" int printf'; cp -r red/$2 red/$2-notmpl; cd red/$2-notmpl; o=$(sed 's/ (.*//' order); for f in $o; do [ -e $f ] || touch $f; done; sed -i '/^template/d' *.cpp
for c in "g++ -pedantic-errors" $Q/ftlc-0.5.5/ftlc; do $c -w $o -o $F/work/m-$2.out >m.log 2>&1; echo ">> $2 without the file-local templates: ${c##*qt/} exit $? $(grep -m1 -o 'error:.*' m.log)"; done
