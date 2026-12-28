#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# traps.sh (from patches/tools, for the baseline and everything on): small programs that caught the earlier mistakes of delayed bodies, in several file orders, sources mixed with objects; output compared with g++ (same order)
P=$(cd "$(dirname "$0")/../../patches" && pwd); H=$P/../final; . $H/scripts/sw.sh; W=$H/work/traps; mkdir -p $W; cp -r $P/small/lazy/. $W/; export FTLC_NOCACHE=1; k=0
A=$T/base/build/ftlc; row l4
one(){ d=$1; shift; cd $W/$d; k=$((k+1)); g=; for x in "$@"; do b=${x%.*}; s=$b.cpp; [ -f $s ] || s=$b.c
    case $s in *.c) gcc -w -c $s -o g$k.$(basename $b).o;; *) g++ -std=c++20 -w -c $s -o g$k.$(basename $b).o;; esac; g+=" g$k.$(basename $b).o"
    case $x in *.o) case $s in *.c) $A -w -c $s -o $x;; *) $A -std=c++20 -w -c $s -o $x;; esac;; esac; done
  g++ $g -o g$k 2>g$k.err; ./g$k >g$k.txt 2>/dev/null; r=
  for v in "everything $F $E" "baseline $A X=1"; do set -- "$@"; read -r n f e <<<"$v"
    env $e $f -std=c++20 -w "$@" -o x$k.$n >x$k.$n.log 2>&1; ./x$k.$n >x$k.$n.txt 2>/dev/null; if [ -s g$k.txt ] && cmp -s g$k.txt x$k.$n.txt; then r+=" $n:same"; elif [ -s g$k.txt ] && cmp -s <(sort g$k.txt) <(sort x$k.$n.txt); then r+=" $n:same-lines-other-order"; else r+=" $n:DIFFERENT"; fi; done; echo "$d [$*]$r"; }
one t a.cpp b.cpp m.cpp; one t m.cpp a.cpp b.cpp; one t b.cpp m.cpp a.cpp
one t2 a.cpp b.cpp c.c m.cpp; one t2 m.cpp c.c b.cpp a.cpp
one t3 a.cpp b.cpp m.cpp z.cpp; one t3 z.cpp m.cpp b.cpp a.cpp
for o in "pl.cpp u.cpp c.c m.cpp" "m.cpp u.cpp pl.cpp c.c" "pl.cpp m.cpp c.c u.cpp" "pl.o u.o c.o m.o" "m.cpp c.o pl.o u.cpp" "c.o pl.o u.cpp m.cpp" "pl.o c.o m.cpp u.o" "u.o m.cpp c.o pl.o"; do one t4 $o; done
for o in "r.cpp s1.cpp s2.cpp s3.cpp" "s1.cpp r.cpp s2.cpp s3.cpp" "s1.cpp s2.cpp s3.cpp r.cpp" "r.o s1.o s2.o s3.o" "s1.cpp r.cpp s2.cpp s3.o" "v1.cpp v2.cpp v3.cpp" "v1.cpp v3.cpp v2.cpp" "v3.cpp v1.cpp v2.cpp"; do one t5 $o; done
