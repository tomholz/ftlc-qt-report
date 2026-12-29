#!/bin/bash
# smalls.sh: three small programs (threads, exceptions, thread-local data) rebuilt by the server; prints what they print. X= switches
cd <qt>/scratch/report/warm/work/s
for a in "tn.cpp t1.c tn.cpp" "tm.cpp t1.c t2.cpp tm.cpp" "nt.cpp nt2.cpp nt.cpp"; do X="FTLC_KEEP=1 $X" ./small.sh $a 2>&1| tail -2 | tr '\n' ' '; grep "changed" log; done; echo
