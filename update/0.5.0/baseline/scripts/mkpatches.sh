#!/bin/bash
# mkpatches.sh: write patches/*.patch from the merged trees in work/ (against clean 0.5.0, -p1) and check that each applies without fuzz and gives the tree back
cd "$(dirname "$0")/.."; W=$PWD/work; C=../../src50-clean; mkdir -p $W/chkp
mk(){ rm -f $W/a $W/b; ln -s $(realpath $C) $W/a; ln -s $(realpath $1) $W/b; (cd $W; diff -ruN a/src b/src | grep -v '^diff -ruN' | sed -E 's/^(---|\+\+\+) (\S+)\t.*/\1 \2/') > patches/$2.patch
  t=$W/chkp/$2.$$; mkdir -p $t; cp -r $C/src $t/src; (cd $t; patch -p1 -F0 -s --no-backup-if-mismatch <$OLDPWD/patches/$2.patch) && diff -rq $t/src $1/src && echo "$2: ok, +$(grep -c '^+[^+]' patches/$2.patch) -$(grep -c '^-[^-]' patches/$2.patch) lines"; }
for d in work/p50/issue-* work/p50/include-cycle; do n=$(basename $d); [ $n = issue-185 ] || mk $d $n; done
mk work/p50/six-fixes-0.4.28 six-fixes-0.5.0; mk work/base baseline-0.5.0
