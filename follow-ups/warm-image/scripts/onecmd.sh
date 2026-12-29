#!/bin/bash
# onecmd.sh <name> <app|widgets> <compiler> [edited file=replacement]: a plain one-command build of the copied sources, timed, under the same cap, CPUs and threads as the server runs
H=$(cd "$(dirname "$0")/.." && pwd); n=$1; w=$2; F=$3; ed=$4
if [ $w = app ]; then C=<qt>/scratch/app-cmd.json R="<qt>/app/=$H/app/" P=0-23 J=12 M=17000M; else C=<qt>/scratch/cache/w6.json R="<qt>/scratch/cache/prog/main.cpp=$H/work/w/main.cpp" P=0-7 J=6 M=12G; fi
python3 - "$C" "$R" "$H/out/$n" > $H/work/$n.sh <<'P'
import json,shlex,sys
d=json.load(open(sys.argv[1])); a,b=sys.argv[2].split('='); c=[x.replace(a,b) for x in d['cmd']]; i=next(i for i,x in enumerate(c) if '/build/ftlc' in x); c=c[i+1:]; c[c.index('-o')+1]=sys.argv[3]
print('cd '+shlex.quote(d['cwd'])); print('$F --time '+' '.join(map(shlex.quote,c))+'; r=$?; cat /sys/fs/cgroup$(sed -n s/^0:://p /proc/self/cgroup)/memory.peak >$PK; exit $r')
P
flock <qt>/scratch/bc/big2.lock flock <qt>/scratch/bc/big.lock bash -c '
 python3 $1/scripts/wait_idle.py ${NEED:-17000} >/dev/null; [ -n "$8" ] && cp "${8%%=*}" $1/work/$2.sav && cp "${8#*=}" "${8%%=*}"
 s=$(date +%s.%N); env $(cat $1/scripts/l4.env) FTLC_NOCACHE=1 FTLC_JOBS=$5 F=$3 PK=$1/work/$2.peak systemd-run --user --scope -q -p MemoryMax=$6 -p MemorySwapMax=0 taskset -c $4 bash $1/work/$2.sh >$1/raw/$2.log 2>&1; r=$?; e=$(date +%s.%N)
 [ -n "$8" ] && cp $1/work/$2.sav "${8%%=*}"
 echo "$2: exit $r, $(python3 -c "print(round($e-$s,2))") s, memory peak $(( $(cat $1/work/$2.peak) >> 20 )) MB, md5 $(md5sum < $1/out/$2 | cut -c1-12), $(stat -c %s $1/out/$2) bytes"' x $H $n $F $P $J $M . "$ed" | tee $H/raw/$n.txt
