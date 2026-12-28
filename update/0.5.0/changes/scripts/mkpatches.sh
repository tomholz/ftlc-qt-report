#!/bin/bash
# mkpatches.sh: writes patches/*.patch from the step trees in work/n (each against the one before, -p1) and checks that they apply without fuzz to the 0.5.0 baseline and give the measured source
set -e; cd "$(dirname "$0")/.."; W=$PWD/work; n=work/n; t=$W/chkp.$$; mkdir -p $t; cp -r ../baseline/work/base/src $t/src; k=0; prev=base
mk(){ local x=$(realpath $1) y=$(realpath $2); (cd $W; rm -f a b; ln -s $x a; ln -s $y b; diff -ruN a/src b/src | grep -v '^diff -ruN' | sed -E 's/^(---|\+\+\+) (\S+)\t.*/\1 \2/') >$3 || true; }
ap(){ (cd $1; patch -p1 -F0 -s --no-backup-if-mismatch <$2); }
rm -f patches/*.patch*; while read -r d name; do k=$((k+1)); p=$PWD/patches/$(printf %02d $k)-$name.patch; mk $n/$prev $n/$d $p.tmp; { grep -A14 "^## $name\$" scripts/patch-notes.txt | sed '1d;/^$/,$d'; echo ---; cat $p.tmp; } >$p; mv $p.tmp $W/; ap $t $p
  echo "$(basename $p): +$(grep -c '^+[^+]' $p) -$(grep -c '^-[^-]' $p)"; prev=$d; done <scripts/steps.txt
diff -r $t/src $n/pack/src && echo "series gives the measured source"
mk $n/base $n/amemo $PWD/patches/all-with-switches.patch; mk $n/base $n/pack $PWD/patches/everything-0.5.0.patch; u=$W/chkq.$$; mkdir $u; cp -r ../baseline/work/base/src $u/; ap $u $PWD/patches/everything-0.5.0.patch; diff -r $u/src $n/pack/src && echo "combined patch gives the measured source: +$(grep -c '^+[^+]' patches/everything-0.5.0.patch) -$(grep -c '^-[^-]' patches/everything-0.5.0.patch)"
v=$W/chkr.$$; mkdir $v; cp -r ../../src50-clean/src $v/; ap $v $PWD/../baseline/patches/baseline-0.5.0.patch; ap $v $PWD/patches/everything-0.5.0.patch; diff -r $v/src $n/pack/src && echo "clean 0.5.0 + baseline patch + combined patch gives it too"
