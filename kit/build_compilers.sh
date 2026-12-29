#!/bin/bash
# build_compilers.sh <ftlc source> <ftlc binary> <output folder> [sixfix] [baseline] [everything] [scanfix]
# For ftlc 0.5.5: source and binary of that release. Only the latest release we measured is kept here; the patches for
# 0.4.28 to 0.5.4 are in the tag `with-older-releases` and are no longer maintained.
# `sixfix` is the five fixes the Widgets program needs on 0.5.5 (two of them for bugs new in 0.5.5: #1040 and #1082).
# Copies the clean source, applies our patches and builds the compilers as ftlc's docs/build.md describes, up to stage 1
# (no precompiled runtime cache, which only saves a little time on small programs). Default: sixfix baseline.
#   sixfix      the fixes this program needs (the name is from 0.4.28, which needed six)
#   baseline    all our correctness fixes: what the report calls "baseline"
#   everything  baseline + every speed and memory change; all are off until their environment variables are set
#   scanfix     baseline + the one-line fix for the slow loop that is new in 0.5.5 (the everything patch has it too)
set -e
[ $# -ge 3 ] || { sed -n 2,11p "$0"; exit 2; }
kit=$(cd "$(dirname "$0")" && pwd); src=$(cd "$1" && pwd); cc=$(realpath "$2"); mkdir -p "$3"; out=$(cd "$3" && pwd); shift 3
[ $# -gt 0 ] || set -- sixfix baseline
ver=$(sed -n 's/.*ftlc_public_version = "\(.*\)";.*/\1/p' "$src/src/version.h")
pv=0.5.5
[ "$ver" = $pv ] || { echo "no patches for ftlc '$ver': this kit follows the latest release we measured, $pv. Patches for 0.4.28 to 0.5.4: tag with-older-releases (not maintained)"; exit 2; }
export FTLC_NOCACHE=1
for name; do
  case $name in
    sixfix) patches=widgets-fixes-$pv.patch;;
    baseline) patches=baseline-$pv.patch;;
    everything) patches="baseline-$pv.patch everything-on-baseline-$pv.patch";;
    scanfix) patches="baseline-$pv.patch read-line-scan-$pv.patch";;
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
