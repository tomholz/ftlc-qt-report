#!/bin/bash
# thp.sh [runs]: the final -O3 build with transparent huge pages as the compiler asks for them and switched off for the build (NOTHP=1),
# interleaved; /proc/vmstat counters before and after each run. Output: raw/thp-final.txt (+ raw/fq-thpf-<on|off>-<n>.json)
H=$(cd "$(dirname "$0")/.." && pwd); cd $H; . scripts/fenv.sh
vm(){ grep -E "^(thp_fault_alloc|thp_fault_fallback|compact_stall|pgfault) " /proc/vmstat | tr '\n' ' '; }
one(){ a=$(vm); env $2 FTLC_PREFIX_C=1 PIN=0-23 CAP=18G WEIGHTS=$W/orch/wt-ua8.json CMD=$W/un/ua8.json MAINMAP=$W/un/ua8-map2.json python3 scripts/fq.py thpf-$1 python3 $W/bin/orch.py build $W/t1/build/ftlc.pgo $W/orch/specs-ua8d.json $W/out/thpf 24 >/dev/null 2>&1; b=$(vm)
  python3 - "$1" "$a" "$b" <<'PY'
import sys,json
n,a,b=sys.argv[1:]; a=a.split(); b=b.split(); d=json.load(open(f'raw/fq-thpf-{n}.json'))
print(f"{n}: wall {d['wall']:.2f} s, user {d['user']:.1f} s, sys {d['sys']:.1f} s, rc {d['rc']};", ', '.join(f"{a[i]} +{int(b[i+1])-int(a[i+1])}" for i in range(0,len(a),2)))
PY
}
{ echo "# final -O3 build, 24 jobs: huge pages on (as the compiler asks) and off (prctl PR_SET_THP_DISABLE), interleaved; uptime:$(uptime | cut -d, -f1)"
  echo "# /sys/kernel/mm/transparent_hugepage: enabled=$(cat /sys/kernel/mm/transparent_hugepage/enabled) defrag=$(cat /sys/kernel/mm/transparent_hugepage/defrag)"
  for r in $(seq ${1:-3}); do one on-$r NOTHP=; one off-$r NOTHP=1; done; } | tee raw/thp-final.txt
