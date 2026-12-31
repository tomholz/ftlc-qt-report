#!/bin/bash
# w.sh <name> <compiler> [VAR=value...]: Widgets program with the kit, CPUs 0-7, cap 12 GB (WCAP), under the lock. work/wk2/widgets-<name>.log, console in raw/kit/<name>.txt
H=$(cd "$(dirname "$0")/.." && pwd); n=$1 c=$2; shift 2; mkdir -p $H/raw/kit
flock $H/../../bc/big.lock env X=1 "$@" timeout 900 python3 $H/../stage/kit/build_widgets.py --ftlc $c --qtbase $H/../kit/work/fresh/qtbase --work $H/work/wk2 --name $n --wrap "systemd-run --user --scope -q -p MemoryMax=${WCAP:-12G} -p MemorySwapMax=0 taskset -c 0-7" >$H/raw/kit/$n.txt 2>&1
grep -E 'exit code|prints|killed' $H/raw/kit/$n.txt
sed 's/\x1b\[[0-9;]*m//g' $H/work/wk2/widgets-$n.log | grep -a 'error: ' | sed 's/.*error: //' | sort | uniq -c | sort -nr | head -${TOP:-12}
