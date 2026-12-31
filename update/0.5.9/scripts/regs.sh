#!/bin/bash
# regs.sh <compiler>...: the four small examples of ../v055/regressions-agent (what GCC gives: 0, 0, 0, prints 7) with each compiler
H=$(cd "$(dirname "$0")/.." && pwd); R=$H/../v055/regressions-agent; P=$(mktemp -u -p <tmp>
for d in lookup-before-declaration enumerator-and-struct template-sees-other-files-function empty-base-constexpr; do for c; do
  (cd $R/$d; rm -f $P; r=$($c -w $([ $d = empty-base-constexpr ] && echo -std=c++20) $(ls *.cpp *.c 2>/dev/null) -o $P 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -m1 error | cut -c1-110); [ -x $P ] && r="$($P | tr '\n' ' ')exit $?"; echo "$d | ${c#$H/work/} | $r"; rm -f $P); done; done
