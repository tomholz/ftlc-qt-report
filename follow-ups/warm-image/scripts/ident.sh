#!/bin/bash
# ident.sh: with every switch of this work off, does the compiler write the same Widgets program as the 0.5.0 everything-on compiler?
H=<qt>/scratch/report/warm; mkdir -p $H/work/id
python3 - > $H/work/id/cmd.sh <<'P'
import json,shlex
d=json.load(open('<qt>/scratch/cache/w6.json')); c=d['cmd']; i=next(i for i,x in enumerate(c) if '/build/ftlc' in x); c=c[i+1:]; o=c.index('-o'); c[o+1]='$OUT'
print('cd '+shlex.quote(d['cwd'])); print('exec $F --time '+' '.join('"$OUT"' if x=='$OUT' else shlex.quote(x) for x in c))
P
for v in "base <qt>/scratch/report/v050all/work/n/pack/build/ftlc" "mine $H/t/build/ftlc.w"; do set -- $v
  env $(cat $H/scripts/l4.env) FTLC_NOCACHE=1 FTLC_JOBS=6 OUT=$H/work/id/$1 F=$2 systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7 bash $H/work/id/cmd.sh > $H/work/id/$1.log 2>&1; echo "$1: exit $?"; done
cmp $H/work/id/base $H/work/id/mine && echo SAME; md5sum $H/work/id/base $H/work/id/mine
