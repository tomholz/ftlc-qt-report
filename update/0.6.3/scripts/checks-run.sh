#!/bin/bash
# checks-run.sh: everything after the timed session, in the order used for 0.6.1: single Widgets runs (four fixes only, switches off, ftlc-cuda),
# the small examples with ftlc-cuda, the two waves of untimed checks, then the application's tests and the start check
cd "$(dirname "$0")/.."
scripts/wr.sh s min63 off63 cuda63 > raw/single.log 2>&1
scripts/cuda-examples.sh > raw/cuda-examples.txt 2>&1
scripts/wave.sh 1 > raw/wave1.log 2>&1; scripts/wave.sh 2 > raw/wave2.log 2>&1
scripts/tests.sh > raw/tests.log 2>&1; echo CHECKS-RUN DONE
