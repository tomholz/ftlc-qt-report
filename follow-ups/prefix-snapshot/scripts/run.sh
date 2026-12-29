#!/bin/bash
# run.sh <name> <cmd...>: one command in the no-network box with the application's folders visible and OUR OWN copy of the application's sources
# (forkbuild/instant/pf/appsrc) bound at <qt>/app/src; result in ../raw/fk-<name>.{json,txt}
H=$(cd "$(dirname "$0")" && pwd); . $H/app-env.sh; n=$1; shift
exec python3 $H/fk.py $n --bind <qt>/scratch/forkbuild/instant/pf/appsrc <qt>/app/src "$@"
