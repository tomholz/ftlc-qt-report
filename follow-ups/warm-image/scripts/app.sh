#!/bin/bash
# app.sh <name> <tail: small|own|file:file> <step>...: the application from the copy of its sources in app/. F= compiler, X= more switches, CAP=
# In steps, S/ stands for app/src/src/, D/ for work/edits/
H=$(cd "$(dirname "$0")/.." && pwd); n=$1 t=$2; shift 2; S=$H/app/src/src
case $t in small) t=$(for f in main.cpp util/json_readers.cpp ui/mainwindow.cpp ui/fieldvalidity.cpp; do printf "$S/$f:"; done);;
 own) t=$(python3 -c "import json;print(':'.join(x.replace('/qt/app/','/qt/scratch/report/warm/app/') for x in json.load(open('<qt>/scratch/app-cmd.json'))['src'] if '/qt/app/' in x))");;
 one=*) t=$S/${t#one=};;
 item) t=$(cat $H/work/item-users.txt);; esac
export F=${F:-$H/t/build/ftlc.w} E="$(cat $H/scripts/l4.env) $X" CAP=${CAP:-17000M} J=${J:-12} PIN=0-23 REMAP="<qt>/app/=$H/app/" TAIL=${t%:}
a=(); for s; do s=${s//S\//$S/}; a+=("${s//D\//$H/work/edits/}"); done
flock <qt>/scratch/bc/big2.lock flock <qt>/scratch/bc/big.lock bash -c 'h=$1; shift; python3 $h/scripts/wait_idle.py ${NEED:-17000} && timeout 900 python3 $h/scripts/warm.py "$@"' x $H $n <qt>/scratch/app-cmd.json "${a[@]}"
sed 1d $H/raw/$n.txt | grep -a "^   " | cut -c1-170 | head -${L:-45}
