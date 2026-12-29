#!/bin/bash
# edit.sh <name> [compiler]: one main command of the application on my private copy of a finished build (forkbuild/instant/edit, bound over batch/app) and of the sources (forkbuild/instant/appsrc)
H=$(cd "$(dirname "$0")" && pwd); . $H/app-env.sh; B=<qt>/scratch/forkbuild; I=$B/instant; n=$1; F=${2:-$B/agent/fk4/build/ftlc}
CMD=$A/app-cmd-O3.json CAP=${CAP:-14G} python3 $H/fk.py $n --bind $I/edit $B/batch/app --bind $I/appsrc <qt>/app/src python3 $B/batch/bin/app_link.py $F $B/batch/app/A--j24.2 $B/batch/app/objs-A--j24.2 24 $EXTRA > /dev/null
python3 -c "import json;o=json.load(open('$H/../raw/fk-$n.json'));print('$n','rc',o['rc'],'wall',o['wall'],'cpu',o['cpu'],'mem',o['anon_peak_GiB'],end=' | ')"; grep -h -E "compiled|error" $H/../raw/fk-$n.txt | head -3 | cut -c1-200
