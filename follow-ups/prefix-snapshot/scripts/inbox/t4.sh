# t4.sh <tag> <prefix header> [jobs]: all application sources through the snapshot of a first build, then (objects removed) through the
# RESIDENT snapshot that the first build left (--prefix-server); byte comparison of both with the plain objects of t3.sh <tag> (run that first)
P=<qt>/scratch/forkbuild/instant/pf; W=$P/w; tag=$1; H=$2; J=${3:-12}
cd $W/$tag || exit 1; rm -rf srv srv.ftlc first; export SOURCE_DATE_EPOCH=1700000000 FTLC_JOBS=$J FTLC_PREFIX_LOG=1 OPTS=--prefix-server
python3 $P/bin/grp.py $P/build/ftlc $W/$tag/srv $H @$W/app.lst
pid=$(cat srv.ftlc/prefix-*.pid); echo "resident snapshot: pid $pid"; grep -E "^(Rss|Pss|Private_Dirty|Shared_Dirty):" /proc/$pid/smaps_rollup | tr '\n' ' '; echo
mkdir first; mv srv.ftlc/*.o first/; ls first | wc -l
python3 $P/bin/grp.py $P/build/ftlc $W/$tag/srv $H @$W/app.lst
for d in first srv.ftlc; do same=0; diff=0; for f in plain.ftlc/*.o; do if cmp -s $f $d/$(basename $f); then same=$((same+1)); else diff=$((diff+1)); echo DIFF $f; fi; done; echo "$d: same $same differ $diff"; done
kill $pid
