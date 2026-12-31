#!/bin/bash
# chk_regs.sh: every example of ../stage/update/0.5.7/regressions with g++, released 0.5.10, the baseline and everything (switches off and on)
H=$(cd "$(dirname "$0")/.." && pwd); . $H/scripts/sw.sh; R=$H/../stage/update/0.5.7/regressions; P=<tmp>
one(){ rm -f $P; r=$("$@" -o $P 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -m1 error: | sed 's/.*error: //' | cut -c1-80); [ -x $P ] && { $P; r="exit $?"; }; echo "$r"; }
run(){ d=$1; shift; cd $R/$d; echo "## $d: $*"; echo "  g++:            $(one g++ -std=c++23 "$@")"; echo "  released 0.5.10: $(one <qt>/ftlc-0.5.10/ftlc -w "$@")"; echo "  baseline:       $(one $H/work/baseline/build/ftlc -w "$@")"
  echo "  everything off: $(one $H/work/everything/build/ftlc -w "$@")"; echo "  everything on:  $(one env $SW $H/work/everything/build/ftlc -w "$@")"; }
export FTLC_NOCACHE=1
for d in member-body-unnamed-namespace static-function-as-template-argument template-named-like-library using-declaration-unnamed-namespace; do run $d a.cpp b.cpp; done
run baseline-loses/cause-1 main.cpp u2.cpp u1.cpp; run baseline-loses/cause-2 main.cpp u2.cpp u1.cpp u0.cpp
run template-in-header-sees-other-files-function a.cpp b.cpp; run template-in-header-sees-other-files-function a.cpp b.cpp c.cpp
# the patches of the three examples against the clean source
for d in member-body-unnamed-namespace static-function-as-template-argument template-named-like-library; do (cd $H/work/clean && patch -p1 -F0 --dry-run -s < $R/$d/fix.patch >/dev/null && echo "$d/fix.patch applies to clean 0.5.10") || echo "$d/fix.patch FAILS"; done
