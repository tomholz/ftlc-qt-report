# t3.sh <tag> <prefix header> [jobs]: all application sources, plain (each alone with the prefix as forced include) and through the snapshot; byte comparison
P=<qt>/scratch/forkbuild/instant/pf; W=$P/w; tag=$1; H=$2; J=${3:-12}
rm -rf $W/$tag; mkdir -p $W/$tag; cd $W/$tag
SOURCE_DATE_EPOCH=1700000000 FTLC_JOBS=$J FTLC_PREFIX=plain python3 $P/bin/grp.py $P/build/ftlc $W/$tag/plain $H @$W/app.lst
SOURCE_DATE_EPOCH=1700000000 FTLC_JOBS=$J FTLC_PREFIX_LOG=1 python3 $P/bin/grp.py $P/build/ftlc $W/$tag/snap $H @$W/app.lst
ls plain.ftlc | wc -l; ls snap.ftlc | wc -l
same=0; diff=0; for f in plain.ftlc/*.o; do if cmp -s $f snap.ftlc/$(basename $f); then same=$((same+1)); else diff=$((diff+1)); echo DIFF $f; fi; done; echo same $same differ $diff
