#!/bin/bash
# build_compilers.sh <ftlc 0.4.28 source> <ftlc 0.4.28 binary> <output folder> [sixfix] [baseline] [everything]
# Copies the clean source, applies our patches and builds the compilers as ftlc's docs/build.md describes, up to stage 1
# (no precompiled runtime cache, which only saves a little time on small programs). Default: sixfix baseline.
#   sixfix      the six fixes this program needs
#   baseline    all our correctness fixes: what the report calls "baseline"
#   everything  baseline + every speed and memory change; all are off until their environment variables are set
set -e
[ $# -ge 3 ] || { sed -n 2,7p "$0"; exit 2; }
kit=$(cd "$(dirname "$0")" && pwd); src=$(cd "$1" && pwd); cc=$(realpath "$2"); mkdir -p "$3"; out=$(cd "$3" && pwd); shift 3
[ $# -gt 0 ] || set -- sixfix baseline
export FTLC_NOCACHE=1
for name; do
  case $name in
    sixfix) patches=six-fixes-0.4.28.patch;;
    baseline) patches=baseline-0.4.28.patch;;
    everything) patches="baseline-0.4.28.patch everything-on-baseline.patch";;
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
