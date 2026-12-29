# edits2.sh <name> <prefix header or -> <jobs> [options]   (inside ONE box; after edits.sh <name> ..., same arguments)
# One more scenario in forkbuild/instant/pf/app/<name>: all application sources edited EXCEPT util/json_readers.cpp and
# util/json_writers.cpp (the two outliers: 18.4e9 and 8.1e9 instructions, compiled on one thread each in a batch, they bound the wall time
# of every batch that holds them). Results: forkbuild/instant/pf/w/ed-<name>-b/.
P=<qt>/scratch/forkbuild/instant/pf; n=$1; pre=$2; j=$3; shift 3; opts=("$@")
export SOURCE_DATE_EPOCH=1700000000
A=<qt>/app/src/src; R=$P/w/ed-$n-b; rm -rf $R; mkdir -p $R/orig
OBJS=${OBJS:-<qt>/scratch/forkbuild/batch/app/objs-A--j24.2}
build() { FTLC_PREFIX_LOG=1 FTLC_COUNT=$R/count-$1.txt python3 $P/bin/step.py $1 $R/steps.jsonl <qt>/scratch/forkbuild/instant/bin/icount $R/ic-$1.txt \
          python3 $P/bin/app_build.py $P/build/ftlc $P/app/$n $OBJS $j $pre "${opts[@]}" | cut -c1-500; }
edit() { for f in "$@"; do [ -e $R/orig/$(echo $f | tr / _) ] || cp -p $A/$f $R/orig/$(echo $f | tr / _); echo "// edit $(date +%s%N)" >> $A/$f; done; }
all=$(sed -n 's/^!\{0,1\}<qt>\/app\/src\/src\///p' $P/w/app.lst | grep -v 'util/json_readers.cpp\|util/json_writers.cpp')
build up; build null
for rep in 1 2 3; do edit $all; build all118-$rep; done
for p in $P/app/$n.ftlc/prefix-*.pid; do [ -e $p ] && kill $(cat $p); done
for f in $all; do o=$R/orig/$(echo $f | tr / _); [ -e $o ] && cp -p $o $A/$f; done
cd $P/appsrc && find . -newer $R/orig -type f | head
