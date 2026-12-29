#!/bin/bash
# try-trim.sh <name> <command prefix> <trimmed Qt> <mode> [jobs] [compiler]: one build of the application against a trimmed Qt (a.py with its command, objects and Qt folder)
cd "$(dirname "$0")"; B=<qt>/scratch/forkbuild; export CMD=$2${TESTS:+tests}${TESTS:-app}-cmd-O3.json; [ -n "$TESTS" ] && CMD=$2tests-cmd-O3.json; export OBJECTS=$2objects${TESTS:+-tests}.json QTB=$3 WEIGHTS=$B/batch/app/u1-t4.phases
python3 a.py $1 ${6:-$B/batch/tc/build/ftlc} $4 ${5:-24}
