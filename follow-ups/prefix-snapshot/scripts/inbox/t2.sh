P=<qt>/scratch/forkbuild/instant/pf; W=$P/w; A=<qt>/app/src/src
H=<qt>/scratch/forkbuild/instant/w/split/prefix.h
rm -rf $W/t2; mkdir -p $W/t2; cd $W/t2
FTLC_PREFIX=plain python3 $P/bin/grp.py $P/build/ftlc $W/t2/plain $H $A/ui/fieldvalidity.cpp $A/util/json_readers.cpp
FTLC_PREFIX_LOG=1 python3 $P/bin/grp.py $P/build/ftlc $W/t2/snap $H $A/ui/fieldvalidity.cpp $A/util/json_readers.cpp
ls -l plain.ftlc snap.ftlc
for f in plain.ftlc/*.o; do cmp $f snap.ftlc/$(basename $f) && echo same $f; done
