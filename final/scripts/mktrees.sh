#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# mktrees.sh <fresh dir>: make the three source trees from the clean 0.4.28 source, in the order written here.
#   base = baseline; all = base + everything except the pack-element patch; allp = all + pack-element (it changes ftlc's library headers and cannot have a switch)
# Every patch must apply without fuzz. Patches that needed a change by hand are in patches/ (see patches/ORDER.md).
set -e
H=$(cd "$(dirname "$0")/.." && pwd); R=$H/..; S=${QT_ROOT:?}/scratch; W=$1; mkdir $W; W=$(cd $W && pwd)
ap(){ local o; o=$(cd $W/$1; patch -p1 -F0 --no-backup-if-mismatch <$2 2>&1) || { echo "FAILS: $1 $2"; echo "$o"; exit 1; }; echo "$1: $(basename $2)$(grep -q fuzz <<<"$o" && echo " (fuzz)")"; }
mkdir $W/base; cp -r $S/src28-clean/src $W/base/src
ap base $R/patches/series/01-correctness-fixes.patch
ap base $R/patches/series/02-array-parameter-const.patch
ap base $R/blockers/patches/issue-190-correction.patch
ap base $H/patches/b4-scratch-release-always.patch
mkdir $W/all; cp -r $W/base/src $W/all/src
for n in 03 04 05 06 08 09 10 11 12 13; do ap all $(ls $R/patches/series/$n-*.patch); done
ap all $H/patches/14-delayed-bodies.rebased.patch
for n in 15 16 17; do p=$H/patches/$n.rebased.patch; [ -e $p ] || p=$(ls $R/patches/series/$n-*.patch); ap all $p; done
ap all $R/memory/patches/three-prototypes.diff
ap all $H/patches/coawait-one-pass.patch
ap all $R/reproducers/2-auto-variable-template/auto-memo.patch
mkdir $W/allp; cp -r $W/all/src $W/allp/src
ap allp $R/reproducers/2-auto-variable-template/pack-element.patch
