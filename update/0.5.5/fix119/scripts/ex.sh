#!/bin/bash
# ex.sh <compiler>...: small examples, one line per compiler
cd "$(dirname "$0")/../ex"; export FTLC_NOCACHE=1; O=$(mktemp -d ../work/exXXXX); O=$(realpath $O)
for c; do for x in "final f main" "v_nons f main" "k1 f mid main" "k1 f midh main" "k1 f midf main" "k1 f mid2 main" "v_l1 f main" "t1 f main" "issue119 f main" "i1090 first local main"; do
 set -- $x; d=$1; shift; f=${*/%/.cpp}; o=$O/$RANDOM$RANDOM; e=$(cd $d; $c $([ $c = g++ ] && echo "-pedantic-errors -std=c++23") $f -o $o 2>&1 | grep -m1 'error'); if [ -x $o ]; then $o; r="exit $?"; else r="REJECTED: $e"; fi; echo "${c#<qt>/} | $x | $r"; done; done
