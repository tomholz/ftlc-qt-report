#!/bin/bash
# one-command.sh <name> <row> <widgets|app>: the normal build (one command, linked program), 24 CPUs, 12 back-end threads, cap CAP (default 17500 MB)
H=$(cd "$(dirname "$0")/.." && pwd); Q=$H/../..; H0=$H; . $Q/report/v050all/scripts/sw.sh; row $2; H=$H0
case $3 in widgets) C=$Q/cache/w6.json;; app) C=$Q/app-cmd.json;;  tests3) C=$H/work/tests-cmd-O3.json;; esac
{ echo "row $2: $F $E"; env CAP=${CAP:-17500M} PIN=0-23 J=12 TAIL=200000 $E python3 $Q/bc/integrate/apprun.py $F $C $H/work/$1.bin 2>&1 | grep -v UNDEF; } >$H/raw/$1.txt
echo "$1 $(grep -a WALL $H/raw/$1.txt) $(grep -aE 'lex|sema|codegen' $H/raw/$1.txt | awk '{for(i=1;i<=NF;i++) if($i=="us"){printf "%.1f ",$(i-1)/1e6;break}}')"
