#!/bin/bash
# build_compilers.sh <ftlc source> <ftlc binary> <output folder> [sixfix] [baseline] [everything] [scanfix]
# For ftlc 0.4.28 or 0.5.0 to 0.5.5: source and binary of the same release. The patches are chosen by the version in src/version.h.
# 0.5.2 repairs #169 and #211 itself, so from there on the patches leave those two out and `sixfix` has five fixes.
# 0.5.3 has four of our speed changes itself (#863, #864, #867, #869), so its `everything` patch leaves those out.
# 0.5.5 changed much of the same code and repairs many of the issues itself: it has its own three patches, and `sixfix` is the
# five fixes the Widgets program needs there (two of them for bugs new in 0.5.5: #1040 and #1082).
# Copies the clean source, applies our patches and builds the compilers as ftlc's docs/build.md describes, up to stage 1
# (no precompiled runtime cache, which only saves a little time on small programs). Default: sixfix baseline.
#   sixfix      the six fixes this program needs
#   baseline    all our correctness fixes: what the report calls "baseline"
#   everything  baseline + every speed and memory change; all are off until their environment variables are set
#   scanfix     0.5.5 only: baseline + the one-line fix for the slow loop that is new in 0.5.5 (the everything patch has it too)
set -e
[ $# -ge 3 ] || { sed -n 2,13p "$0"; exit 2; }
kit=$(cd "$(dirname "$0")" && pwd); src=$(cd "$1" && pwd); cc=$(realpath "$2"); mkdir -p "$3"; out=$(cd "$3" && pwd); shift 3
[ $# -gt 0 ] || set -- sixfix baseline
ver=$(sed -n 's/.*ftlc_public_version = "\(.*\)";.*/\1/p' "$src/src/version.h")
case $ver in
  0.4.28) pv=0.4.28 every=everything-on-baseline.patch;;
  0.5.0|0.5.1) pv=0.5.0 every=everything-on-baseline-0.5.0.patch;;
  0.5.2) pv=0.5.2 every=everything-on-baseline-0.5.0.patch;;
  0.5.3|0.5.4) pv=0.5.2 every=everything-on-baseline-0.5.3.patch;;
  0.5.5) pv=0.5.5 every=everything-on-baseline-0.5.5.patch six=widgets-fixes-0.5.5.patch;;
  *) echo "no patches for ftlc '$ver' (0.4.28 and 0.5.0 to 0.5.5 only)"; exit 2;;
esac
export FTLC_NOCACHE=1
for name; do
  case $name in
    sixfix) patches=${six:-six-fixes-$pv.patch};;
    baseline) patches=baseline-$pv.patch;;
    everything) patches="baseline-$pv.patch $every";;
    scanfix) [ $ver = 0.5.5 ] || { echo "scanfix is for 0.5.5 only"; exit 2; }; patches="baseline-$pv.patch read-line-scan-0.5.5.patch";;
    *) echo "unknown compiler: $name"; exit 2;;
  esac
  mkdir "$out/$name"; cp -r "$src/src" "$out/$name/src"; cd "$out/$name"; mkdir -p build/gen
  for x in $patches; do patch -p1 -F0 --no-backup-if-mismatch -s -i "$kit/patches/$x"; done
  flags="-std=c++23 -O3 -w"
  "$cc" $flags src/tools/mkembed.cpp -o build/mkembed; build/mkembed src build/gen >/dev/null
  "$cc" $flags -Isrc -Ibuild/gen src/tools/mkimage.cpp -o build/mkimage; build/mkimage build/gen/libimage.bin build/gen/libimage_embed.cpp >/dev/null
  "$cc" $flags -Isrc -Ibuild/gen src/unity.cpp -static -o build/ftlc
  echo "$out/$name/build/ftlc"
done
