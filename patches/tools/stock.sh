#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# stock.sh <outfile>: each idea alone on top of the RELEASED 0.4.28 source, on a program that the released compiler can build.
# Prints seconds, instructions and peak for: released source, the same plus the patch with the switch off, and on. Each group of six builds takes one slot.
P=$(cd "$(dirname "$0")/.." && pwd); T=${T:?scratch directory}; PF=${QT_ROOT:?}/scratch/bc/profile/perf/usr/bin/perf; export FTLC_NOCACHE=1 FTLC_JOBS=6
one(){ # label dir compiler env files...
  l=$1; d=$2; c=$3; e=$4; shift 4
  for r in 1 2; do o=$T/out.$l
  s=$(cd $d; env ${e:-X=1} taskset -c ${PIN:-0-7} /usr/bin/time -f 'T %e %M' $PF stat -x, -e cpu_core/instructions/u $P/work/st/$c/build/ftlc -std=c++20 -w "$@" -o $o 2>&1; echo "rc $?")
  rc=$( [ -e $o ] && { $o >/dev/null 2>&1; echo $?; } || echo none)
  echo "$l | $(grep -oP '^T \K\S+' <<<"$s") s | $(awk -F, '/instructions/{printf "%.2f",$1/1e9}' <<<"$s") Ginstr | $(grep -oP '^T \S+ \K\d+' <<<"$s" | awk '{printf "%.0f",$1/1024}') MB | exit of program $rc | $( [ -e $o ] && sha256sum <$o | cut -c1-12) $(grep -m1 -i error <<<"$s" | cut -c1-150)"; rm -f $o; done; }
trio(){ export -f one; export P PF T; ${QT_ROOT:?}/scratch/bc/slot bash -c "$(declare -f trio1); trio1 \"\$@\"" _ "$@"; }
trio1(){ k=$1; sw=$2; d=$3; shift 3; one $k-released $d s-none "" "$@"; one $k-off $d s-$k "" "$@"; one $k-on $d s-$k "$sw" "$@"; }
gen(){ d=$T/g-$1; mkdir -p $d; (cd $d; g=$2; shift 2; python3 $P/gens/$g.py "$@" >a.out.txt); echo $d; }
d=$(gen ops ops 1600 5000); (cd $d; python3 $P/gens/ops.py 1600 5000 >a.cpp)
trio INDEX FTLC_FAST_OPS=1 $d a.cpp; trio MEMO FTLC_FAST_OPMEMO=1 $d a.cpp
(cd $d; sed 's/ = delete;/;/' a.cpp >b.cpp); echo "-- operators not deleted"; trio INDEX FTLC_FAST_OPS=1 $d b.cpp; trio MEMO FTLC_FAST_OPMEMO=1 $d b.cpp
d=$(gen sig sig 12000); trio SIG FTLC_FAST_SIG=1 $d a.cpp
d=$(gen acc friends 3000); trio ACC FTLC_FAST_ACCESS=1 $d a.cpp
d=$(gen link insts 20000); trio LINK FTLC_FAST_LINK=1 $d a.cpp b.cpp
d=$(gen wide casts 300 60); trio WIDE FTLC_LATE_WIDE=1 $d $(cd $d; ls *.cpp)
d=$(gen arms arms 400 400); trio ARMS FTLC_X_ARMS=1 $d $(cd $d; ls *.cpp)
d=$(gen hdr headers 300 600); trio HDR FTLC_HDRMEMO=1 $d $(cd $d; ls *.cpp)
echo "-- macro dependencies (issue 393)"; d=$(gen deps deps 4000 600); trio HDR FTLC_HDRMEMO=1 $d a.cpp b.cpp
d=$(gen hfr swap 3000 6000); trio HFR FTLC_LAZYALL=2 $d a.cpp
d=$(gen lazy unused 1 none); (cd $d; python3 $P/gens/unused.py 2000 out | sed '/^int main/d' >a.cpp; echo 'int main() { return 0; }' >m.cpp); trio LAZY FTLC_LAZYALL=1 $d m.cpp a.cpp
