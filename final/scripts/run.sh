#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# run.sh <app|widgets|tests> <round> <row>...: one capped build per row under both locks on an idle machine; raw/<what>/<row>.<round>.txt, program work/out/<what>-<row>.<round>
# app, tests: 24 CPUs, 12 back-end threads, cap 19500 MB. widgets: CPUs 0-7, 6 threads, cap 8 GB. No swap, no ftlc cache.
H=$(cd "$(dirname "$0")/.." && pwd); Q=${QT_ROOT:?}/scratch; . $H/scripts/sw.sh; w=$1 r=$2; shift 2; mkdir -p $H/raw/$w $H/work/out
case $w in app) C=$Q/app-cmd.json L="CAP=19500M PIN=0-23 J=12" need=20000;; tests) C=$Q/bc/orch/tests-nossl.json L="CAP=19500M PIN=0-23 J=12" need=20000;; widgets) C=$Q/cache/w6.json L="CAP=${WCAP:-8G} PIN=0-7 J=6" need=9000;; esac
export H Q w r C L need
one(){ o=$H/raw/$w/$n.$r.txt
  for i in $(seq 200); do a=$(free -m | awk '/^Mem/{print $7}'); b=$(ps -eo comm,pcpu --no-headers | grep -cE '^(ftlc|cc1|perf|ld)'); l=$(cut -d' ' -f1 /proc/loadavg)
    [ $a -ge $need ] && [ $b = 0 ] && [ ${l%.*} -lt 3 ] && break; sleep 3; done
  { echo "row $n; switches: $E"; echo "started $(date "+%F %T")"; echo "before: available ${a} MB, other compilers $b, load $l"; } >$o
  timeout 900 env $L STAT=1 TAIL=200000 $E python3 $Q/bc/integrate/apprun.py $F $C $H/work/out/$w-$n.$r 2>&1 | grep -avE '^\s*$' >>$o
  echo "after: load $(cut -d' ' -f1 /proc/loadavg)" >>$o; }; export -f one
for n; do row $n; export n F E; flock $Q/bc/big2.lock flock $Q/bc/big.lock bash -c one; python3 $H/scripts/sum.py $H/raw/$w/$n.$r.txt; done
