#!/bin/bash
# rebuilds after edits: groups of 32, groups of 16, unbatched
cd "$(dirname "$0")"
NEED=9000 ./idle.sh python3 warm.py <qt>/scratch/forkbuild/batch/tc/build/ftlc An32-j24.2 objs-An32-j24.2 e32
NEED=9000 ./idle.sh python3 warm.py <qt>/scratch/forkbuild/batch/tc/build/ftlc An16-j24.2 objs-An16-j24.2 e16
NEED=9000 ./idle.sh python3 warm.py <qt>/scratch/forkbuild/batch/../agent/fk4/build/ftlc A--j24.2 objs-A--j24.2 e1; echo WARM DONE
