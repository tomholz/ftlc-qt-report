#!/bin/bash
# run.sh <app|widgets|tests> <round> <row>...: one capped build per row under both locks on an idle machine; raw/<what>/<row>.<round>.txt, program work/out/<what>-<row>.<round>
# app, tests: 24 CPUs, 12 back-end threads, cap 16000 MB (0.5.7 session: 19500). widgets: CPUs 0-7, 6 threads, cap 8 GB. No swap, no ftlc cache.
H=$(cd "$(dirname "$0")/.." && pwd); Q=$H/../..; . $H/scripts/sw.sh; w=$1 r=$2; shift 2; mkdir -p $H/raw/$w $H/work/out
case $w in app) C=$Q/app-cmd.json L="CAP=16000M PIN=0-23 J=12" need=16500;; tests) C=$Q/bc/orch/tests-nossl.json L="CAP=16000M PIN=0-23 J=12" need=16500;; widgets) C=$Q/cache/w6.json L="CAP=${WCAP:-8G} PIN=0-7 J=6" need=9000;; esac
export H Q w r C L need
one(){ o=$H/raw/$w/$n.$r.txt ok=0; case $w-$n in *-e*) need=12500;; widgets-*) ;; *) need=16300;; esac
  for i in $(seq 200); do a=$(free -m | awk '/^Mem/{print $7}'); b=$(ps -eo comm,pcpu --no-headers | grep -cE '^(ftlc|cc1|perf|ld)'); l=$(cut -d' ' -f1 /proc/loadavg)
    [ $a -ge $need ] && [ $b = 0 ] && [ ${l%.*} -lt 3 ] && ok=1 && break; sleep 3; done
  [ $ok = 1 ] || { echo "row $n; not run: memory or load: available ${a} MB, needed $need, other compilers $b, load $l" | tee $o; return; }
  { echo "row $n; switches: $E"; echo "started $(date "+%F %T")"; echo "before: available ${a} MB, other compilers $b, load $l"; } >$o
  timeout 900 env $L STAT=1 TAIL=200000 $E python3 $Q/bc/integrate/apprun.py $F $C $H/work/out/$w-$n.$r 2>&1 | grep -avE '^\s*$' >>$o
  echo "after: load $(cut -d' ' -f1 /proc/loadavg)" >>$o; }; export -f one
for n; do row $n; export n F E; flock $Q/bc/big2.lock flock $Q/bc/big.lock bash -c one; grep -q '; not run' $H/raw/$w/$n.$r.txt || python3 $H/scripts/sum.py $H/raw/$w/$n.$r.txt; done
