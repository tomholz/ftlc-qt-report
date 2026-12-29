#!/bin/bash
# sweep-u.sh: real unity files (candidate a) with the UNCHANGED published fork fk4, beside the unbatched build: application, trimmed application, Widgets; tests; edits
cd "$(dirname "$0")"; B=<qt>/scratch/forkbuild; U=$B/batch/un; F=$B/agent/fk4/build/ftlc
a(){ CMD=$U/$2.json python3 a.py $1 $F - ${3:-24}; }
t(){ CMD=$U/$2.json OBJECTS=$B/batch/qt/t4-objects.json QTB=$B/batch/qt/trim4 python3 a.py $1 $F - 24; }
export RO2="$(ls -d <qt>/scratch/onecmd-cache/*/wrap | tr '\n' ' ')"; TESTS=1 CMD=$U/te8.json python3 a.py Ute8 $F - 24; ./run-tests.sh Ute8 | head -c 400; echo; echo TESTS DONE
for i in 1 2; do [ $i = 2 ] && a Ua8.2 a8; a Ub16.$i b16; a Ub32.$i b32; t Ut8.$i at8; t Ut16.$i bt16; a Ub16j12.$i b16 12; a Ua8j12.$i a8 12
CMDW=$U/w16.json python3 w.py U16.$i $F - 24; CMDW=$U/t8.cmd.json python3 w.py U8.$i $F - 24
[ $i = 1 ] && { echo FIRST DONE; for x in "Ua8.1 a8 u8" "Ub16.1 b16 u16"; do set -- $x; CMD=$U/$2.json NEED=9000 ./idle.sh python3 warm.py $F $1 objs-$1 $3 > ../raw/warm-$3.log 2>&1; done; }; done; echo SWEEP DONE
