#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# core19.sh <outdir>: the 19 QtCore tests, one command each, against GCC programs in scratch/coreref. Env: FTLC, PAR (tests at once)
Q=${QT_ROOT:?root of the working folder (ftlc-0.4.28/, ftlc-shim/, scratch/), see verify/README.md}; cd $Q/ftlc-shim; . tools/onecmd-sets.sh; export O=$1 Q CORE CAP=${CAP:-5G} FTLC_JOBS=${FTLC_JOBS:-8}; mkdir -p $O $O/w1 $O/w2
one(){ t=$1; python3 tools/onecmd.py tests/$t.cpp $O/$t $CORE >$O/$t.log 2>&1; f=$(cd $O/w1; timeout 20 $O/$t 2>/dev/null); g=$(cd $O/w2; timeout 20 $Q/scratch/coreref/$t 2>/dev/null); [ -n "$g" ] && [ "$f" = "$g" ] && echo "SAME $t" || echo "DIFF $t $(grep -a -m2 error $O/$t.log | cut -c1-200)"; }; export -f one
one p_base64; ls tests/p_*.cpp | xargs -n1 basename -s .cpp | grep -v '^p_base64$' | xargs -P ${PAR:-2} -I{} bash -c 'one {}'
