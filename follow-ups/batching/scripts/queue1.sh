#!/bin/bash
# trimmed test runner and its tests, then trimmed and untrimmed builds in turn
cd "$(dirname "$0")"; export RO2="$(ls -d <qt>/scratch/onecmd-cache/*/wrap | tr '\n' ' ')"
TESTS=1 ./try-trim.sh try4t2 <qt>/scratch/forkbuild/batch/qt/t4- <qt>/scratch/forkbuild/batch/qt/trim4 n32 > ../raw/try4t.txt 2>&1; ./run-tests.sh try4t2 > ../raw/try4t-run.txt 2>&1
./sweep-t.sh T "1 2" - n32 n32o l4 > ../raw/sweep-t1.log 2>&1
./sweep-wt.sh WT "1 2" - n32 l4 > ../raw/sweep-wt1.log 2>&1
