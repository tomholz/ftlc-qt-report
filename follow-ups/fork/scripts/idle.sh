#!/bin/bash
# idle.sh <cmd...>: wait until NEED MB (default 13000) are available, take both locks, wait at most 45 s for an idle machine, run one timed command
for i in $(seq 400); do [ $(free -m | awk '/^Mem/{print $7}') -ge ${NEED:-13000} ] && break; sleep 3; done
H=$(cd "$(dirname "$0")/.." && pwd); export H
flock $H/../../bc/big2.lock flock $H/../../bc/big.lock bash -c 'for i in $(seq 15); do a=$(free -m | awk "/^Mem/{print \$7}"); b=$(ps -eo comm,pcpu --no-headers | grep -cE "^(ftlc|cc1|perf|ld)"); l=$(cut -d" " -f1 /proc/loadavg); [ $a -ge ${NEED:-13000} ] && [ $b = 0 ] && [ "$(awk "/procs_running/{print \$2}" /proc/stat)" -le 3 ] && break; sleep 3; done; echo "available $a MB load $l"; exec "$@"' _ "$@"
