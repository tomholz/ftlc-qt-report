#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# errors.sh: do the switches change any message? All 72 programs of diagnostics.py with the error in a function that main calls, combined compiler, full text compared
P=$(cd "$(dirname "$0")/.." && pwd); W=$P/work/err; mkdir -p $W; cd $W; . ${QT_ROOT:?}/scratch/bc/integrate/levers.sh; export FTLC_NOCACHE=1; C=$P/work/cc/c-all/build/ftlc
python3 - <<PY
import re
src=open('$P/tools/diagnostics.py').read(); ns={}; exec('import os\n'+src[src.index('pre='):src.index('F=P')],ns)
call={'free function':'f(1)','static function':'f(1)','inline function':'f(1)','member defined outside its class':'A().f(1)','member defined inside its class':'A().f(1)','function template':'f(1)'}
i=0
for e,s in ns['err'].items():
    for c,t in ns['ctx'].items(): open(f'e{i}.cpp','w').write(ns['pre']+t%s+f'\nint use() {{ return {call[c]}; }}\n'); i+=1
open('m.cpp','w').write('int use(); int main() { return use(); }\n')
PY
run(){ env "${@:2}" bash -c 'for i in $(seq 0 71); do echo "== e$i"; '$C' -std=c++20 -w e$i.cpp m.cpp -o x 2>&1; done' >$1.txt; }
run off X=1; echo "messages with switches off: $(grep -c 'error:' off.txt) in $(grep -c == off.txt) programs"
for v in "INDEX FTLC_FAST_OPS=1" "MEMO FTLC_FAST_OPMEMO=1" "SIG FTLC_FAST_SIG=1" "SCR FTLC_FAST_SCRATCH=1" "ACC FTLC_FAST_ACCESS=1" "LINK FTLC_FAST_LINK=1" "WIDE FTLC_LATE_WIDE=1" "ARMS FTLC_X_ARMS=1" "HDR FTLC_HDRMEMO=1" "HFR FTLC_LAZYALL=2" "LAZY FTLC_LAZYALL=1" "NOLAZY $NOLAZY" "ALL $ALL"; do set -- $v; run $1 "${@:2}"; cmp -s off.txt $1.txt && echo "$1: same text" || { echo "$1: DIFFERENT"; diff off.txt $1.txt | head -${N:-12}; }; done
