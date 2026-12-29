#!/bin/bash
# tree.sh <candidate tree against clean> <out dir> <everything tree>: patches/ and fresh trees five, baseline, everything
set -e; F=<qt>/scratch/report/v055/fix119; V=$F/..; C=<qt>/scratch/src055-clean; o=$2; mkdir $o $o/patches
mk(){ (cd $o; rm -f a b; ln -s $1 a; ln -s $2 b; diff -ruN a/src b/src | grep -v '^diff -ruN'; rm -f a b) | sed -E 's/^((---|\+\+\+) \S+)\t.*/\1/'; }
ap(){ (cd $1; patch -p1 -F0 -s --no-backup-if-mismatch <$2); }
mk $C $1 >$o/patches/issue-119.patch
mkdir $o/w-five; cp -r $C/src $o/w-five/; ap $o/w-five $o/patches/issue-119.patch; for n in issue-116 issue-116c issue-1040 enumerator-struct; do (cd $o/w-five; patch -p1 -s --no-backup-if-mismatch <$V/patches/$n.patch) || { echo "$n fails on five"; exit 1; }; done
mkdir $o/w-baseline; cp -r $C/src $o/w-baseline/; ap $o/w-baseline $V/patches/baseline-0.5.5.patch; (cd $o/w-baseline; patch -R -p1 -s --no-backup-if-mismatch <$V/patches/issue-119.patch && patch -p1 --no-backup-if-mismatch <$o/patches/issue-119.patch) || { echo baseline; exit 1; }
mkdir $o/w-everything; cp -r $3/src $o/w-everything/
find $o -name '*.rej' -o -name '*.orig' | sed 's/^/REJECT /'
mk $C $o/w-five >$o/patches/widgets-fixes-0.5.5.patch; mk $C $o/w-baseline >$o/patches/baseline-0.5.5.patch; mk $o/w-baseline $o/w-everything >$o/patches/everything-on-baseline-0.5.5.patch
for t in five baseline everything; do mkdir $o/$t; cp -r $C/src $o/$t/; done
ap $o/five $o/patches/widgets-fixes-0.5.5.patch; ap $o/baseline $o/patches/baseline-0.5.5.patch; ap $o/everything $o/patches/baseline-0.5.5.patch; ap $o/everything $o/patches/everything-on-baseline-0.5.5.patch
for t in five baseline everything; do diff -rq $o/w-$t/src $o/$t/src; done
$V/scripts/build.sh $o/five $o/baseline $o/everything; wc -l $o/patches/*
