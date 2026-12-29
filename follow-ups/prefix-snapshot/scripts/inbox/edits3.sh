# edits.sh <name> <prefix header or -> <jobs> [options, e.g. --prefix-server]   (inside ONE box: a resident snapshot dies with the box)
# The application (993 sources, main command) in forkbuild/instant/pf/app/<name>: brought up to date (a new name = clean build), then
# measured rebuilds after edits (a comment line appended) of single sources, of a header, and of all 120 application sources.
# Results: forkbuild/instant/pf/w/ed-<name>/{steps.jsonl, ic-<step>.txt (instructions of the command's process tree), count-<step>.txt
# (FTLC_COUNT: one line per forked compile), server.txt}. The edited files are restored at the end.
P=<qt>/scratch/forkbuild/instant/pf; n=$1; pre=$2; j=$3; shift 3; opts=("$@")
# SOURCE_DATE_EPOCH is set: without it main.cpp (it uses __DATE__ and __TIME__) is compiled again by every build, also today.
export SOURCE_DATE_EPOCH=1700000000
A=<qt>/app/src/src; R=$P/w/ed-$n; rm -rf $R; mkdir -p $R/orig
OBJS=${OBJS:-<qt>/scratch/forkbuild/batch/app/objs-A--j24.2}
build() { FTLC_PREFIX_LOG=1 FTLC_COUNT=$R/count-$1.txt python3 $P/bin/step.py $1 $R/steps.jsonl <qt>/scratch/forkbuild/instant/bin/icount $R/ic-$1.txt \
          python3 $P/bin/app_build.py ${FT:-$P/build/ftlc} $P/app/$n $OBJS $j $pre "${opts[@]}" | cut -c1-700; }
edit() { for f in "$@"; do [ -e $R/orig/$(echo $f | tr / _) ] || cp -p $A/$f $R/orig/$(echo $f | tr / _); echo "// edit $(date +%s%N)" >> $A/$f; done; }
server() { for p in $P/app/$n.ftlc/prefix-*.pid; do [ -e $p ] || continue; pid=$(cat $p); echo "$1 pid $pid $(grep -E '^(Rss|Pss|Private_Dirty|Shared_Dirty|AnonHugePages):' /proc/$pid/smaps_rollup | tr -s ' \n' ' ')"; done | tee -a $R/server.txt; }
all=$(sed -n 's/^!\{0,1\}<qt>\/app\/src\/src\///p' $P/w/app.lst)
build up; server after-up
build null
for rep in 1 2 3; do for f in ui/fieldvalidity.cpp ui/mainwindow.cpp util/json_readers.cpp; do edit $f; build $(basename $f .cpp)-$rep; done; done
server after-single-edits
edit poe/types/item.h; build item.h-1; server after-item.h-1
edit poe/types/item.h; build item.h-2
edit $all; build all120-1; server after-all120-1
edit $all; build all120-2
edit ui/fieldvalidity.cpp; build fieldvalidity-4
server end
for p in $P/app/$n.ftlc/prefix-*.pid; do [ -e $p ] && kill $(cat $p); done
for f in $all poe/types/item.h; do o=$R/orig/$(echo $f | tr / _); [ -e $o ] && cp -p $o $A/$f; done
cd $P/appsrc && find . -newer $R/orig -type f | head
