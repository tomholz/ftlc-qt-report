# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# compilers and switches used by every script here
P=$(cd "$(dirname "${BASH_SOURCE[0]}")/.."; pwd); S=${QT_ROOT:?}/scratch
FIXED=$S/ftlcfix28/build/ftlc.p28; LEVERS=$S/bc/re28/tree/build/ftlc.m28
. $S/bc/integrate/levers.sh; SLOT=$S/bc/slot; APPRUN=$S/bc/integrate/apprun.py; W6=$S/cache/w6.json; PERF=$S/bc/profile/perf/usr/bin/perf
