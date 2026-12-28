#!/bin/bash
# reuse.sh "<name> <compiler> <switch>..."...: the wrong-reuse reproducers (#386, #388 twice, #389, #390, include cycle), each compared with g++, both file orders
H=$(cd "$(dirname "$0")/.." && pwd); R=$H/../../../ftlc-shim/repros; o=$H/work/reuse; mkdir -p $o; export FTLC_NOCACHE=1
A=("$@")
for d in $R/90-memo-if-before-guard $R/91-memo-ifndef-default/first $R/91-memo-ifndef-default/second $R/92-memo-nested-include $R/93-memo-include-cycle $H/../baseline/repro/include-cycle; do cd $d
  for f in "a.cpp b.cpp" "b.cpp a.cpp"; do g++ -std=c++23 -w $f -o $o/g && g=$($o/g); printf '%-22s %s g++ %s:' "$(basename $d)" "$f" "$(echo $g)"
    for v in "${A[@]}"; do set -- $v; n=$1 c=$2; shift 2; rm -f $o/x; env X=1 $* $c -std=c++23 -w $f -o $o/x 2>/dev/null && r=$($o/x) || r=ERROR; [ "$r" = "$g" ] && printf ' %s ok;' $n || printf ' %s WRONG (%s);' $n "$(echo $r)"; done; echo; done; done
