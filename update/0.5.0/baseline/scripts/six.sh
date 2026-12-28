#!/bin/bash
# six.sh: Widgets program with only the six fixes, then with one of the six left out at a time, all on 0.5.0. raw/six/*.txt
cd "$(dirname "$0")/.."; V=$PWD; Q=$V/../..; mkdir -p raw/six work/six; export CAP=11G PIN=0-7 J=6 STAT=1 TAIL=200000
S="183 119 116 116c 125 211"
for x in all $S; do t=$V/work/six/$x; mkdir $t; cp -r $Q/src50-clean/src $t/src; for n in $S; do [ $n = $x ] || (cd $t; patch -s -p1 -F0 --no-backup-if-mismatch <$V/patches/issue-$n.patch) || echo "$x: $n fails"; done
  scripts/build.sh $t >/dev/null; flock $Q/bc/big.lock timeout 900 python3 $Q/bc/integrate/apprun.py $t/build/ftlc $Q/cache/w6.json $V/work/out/six-$x >raw/six/$x.txt 2>&1
  echo "left out: $x: $(grep -c error: raw/six/$x.txt) errors; $(grep -a WALL raw/six/$x.txt); $(grep -a cpu_core raw/six/$x.txt | cut -c1-20)"; sed 's/\x1b\[[0-9;]*m//g' raw/six/$x.txt | grep -a error: | sed 's/.*error: //' | sort | uniq -c | sort -nr | head -4
  [ -x work/out/six-$x ] && { QT_QPA_PLATFORM=offscreen timeout 20 work/out/six-$x 2>/dev/null; echo "exit $?"; }; done
