#!/bin/bash
# shot-box.sh <program> <dir> <seconds>: ftlc-shim/wayland/shot.sh with the program inside forkbuild/box.sh (no network); the hidden desktop's socket is the only thing passed in
[ -z "$IN" ] && { export IN=1; exec env -u DISPLAY -u WAYLAND_DISPLAY dbus-run-session "$0" "$@"; }
p=$1 d=$2 t=$3; mkdir -p $d/home $d/data $d/sh; s=ftlc-shot-$$; B=<qt>/scratch/forkbuild/box.sh
KWIN_SCREENSHOT_NO_PERMISSION_CHECKS=1 kwin_wayland --virtual --width 1280 --height 900 --no-lockscreen --no-global-shortcuts --socket $s >$d/kwin.log 2>&1 & k=$!
for i in $(seq 50); do [ -S $XDG_RUNTIME_DIR/$s ] && break; sleep .1; done; sleep .5; cd $d
$B --bind $XDG_RUNTIME_DIR/$s /tmp/way env -i PATH=/usr/bin HOME=$d/home XDG_RUNTIME_DIR=$d/home WAYLAND_DISPLAY=/tmp/way QT_QPA_PLATFORM=wayland QT_QPA_FONTDIR=/usr/share/fonts/google-noto LANG=C.UTF-8 QT_FORCE_STDERR_LOGGING=1 timeout $t $p --data-dir $d/data >$d/app.log 2>&1 & a=$!
sleep 3
QT_NO_XDG_DESKTOP_PORTAL=1 HOME=$d/sh XDG_CONFIG_HOME=$d/sh XDG_CACHE_HOME=$d/sh WAYLAND_DISPLAY=$s QT_QPA_PLATFORM=wayland timeout 10 spectacle -b -n -f -o $d/shot.png >$d/shot.log 2>&1; echo "screenshot rc $?"
wait $a; echo "$(basename $p) rc $?"; kill $k; wait $k 2>/dev/null
for q in $(pgrep -u $UID knighttimed); do grep -qzF "DBUS_SESSION_BUS_ADDRESS=$DBUS_SESSION_BUS_ADDRESS" /proc/$q/environ && kill $q; done
