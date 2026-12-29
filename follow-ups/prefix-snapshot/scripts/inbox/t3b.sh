# t3b.sh <tag> <prefix header> [jobs]: only the snapshot half of t3.sh, then the comparison
P=<qt>/scratch/forkbuild/instant/pf; W=$P/w; tag=$1; H=$2; J=${3:-12}
cd $W/$tag; rm -rf snap.ftlc snap
SOURCE_DATE_EPOCH=1700000000 FTLC_JOBS=$J FTLC_PREFIX_LOG=1 python3 $P/bin/grp.py $P/build/ftlc $W/$tag/snap $H @$W/app.lst
ls plain.ftlc | wc -l; ls snap.ftlc | wc -l
same=0; diff=0; for f in plain.ftlc/*.o; do if cmp -s $f snap.ftlc/$(basename $f); then same=$((same+1)); else diff=$((diff+1)); echo DIFF $f; fi; done; echo same $same differ $diff
