#!/bin/bash
# run.sh <name> <cmd...>: one command in the no-network box with the application's folders visible; result in ../raw/fk-<name>.{json,txt}
H=$(cd "$(dirname "$0")" && pwd); . $H/app-env.sh; n=$1; shift
exec python3 $H/fk.py $n --bind $A/app/src <qt>/app/src "$@"
