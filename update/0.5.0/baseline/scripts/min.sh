#!/bin/bash
# min.sh: the application with a compiler that has only the one-issue patches (work/min), not the rest of the baseline
cd "$(dirname "$0")/.."; scripts/build.sh $PWD/work/min; scripts/one.sh $PWD/work/min/build/ftlc $PWD/../../app-cmd.json $PWD/work/out/app-min $PWD/raw/app-min.txt; grep -aE '^rc|error:|WALL|^MEM' raw/app-min.txt | cut -c1-250
