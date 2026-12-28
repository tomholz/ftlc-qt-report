#!/bin/bash
# iso.sh <program> <home> <seconds> [args]: run without network, with an empty home, offscreen
p=$1 h=$2 t=$3; shift 3; mkdir -p $h
exec env -i PATH=$PATH HOME=$h XDG_RUNTIME_DIR=$h QT_QPA_PLATFORM=offscreen QT_QPA_FONTDIR=/usr/share/fonts/google-noto LANG=C.UTF-8 QT_FORCE_STDERR_LOGGING=1 unshare -rn sh -c 'ip link set lo up; exec timeout "$@"' sh $t $p "$@"
