P=<qt>/scratch/forkbuild/instant/pf; H=<qt>/scratch/forkbuild/instant/w/split; A=<qt>/app/src/src; cd $P/w/e1; rm -rf ic2.txt cnt.txt g1 g1.ftlc
cp empty.cpp empty2.cpp
FTLC_COUNT=$P/w/e1/cnt.txt FTLC_JOBS=4 <qt>/scratch/forkbuild/instant/bin/icount ic2.txt python3 $P/bin/grp.py $P/build/ftlc $P/w/e1/g1 $H/prefix.h $P/w/e1/empty.cpp $P/w/e1/empty2.cpp $A/ui/fieldvalidity.cpp $A/ui/mainwindow.cpp
cat ic2.txt; cat cnt.txt
