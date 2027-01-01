#!/bin/bash
# self.sh <compiler> [extra flags...]: the compiler builds ftlc 0.6.2 (tree a) once; prints wall, user, sys, faults, peak
c=$1; shift; cd <qt>/scratch/report/quest5/up062/a; export FTLC_NOCACHE=1
/usr/bin/time -f "wall %e s  user %U s  sys %S s  minor faults %R  peak %M KB" $c -std=c++23 -O3 -w -Isrc -Ibuild/gen "$@" src/unity.cpp -static -o <tmp>
