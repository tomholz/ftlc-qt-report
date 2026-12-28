#!/bin/bash
# box.sh <command...>: run without network; of /home only this folder (writable) and the listed read-only folders are visible
F=<qt>/scratch/forkbuild
ro=(); for d in <qt>/ftlc-0.5.1 <qt>/ftlc-0.5.0 <qt>/scratch/report/stage/kit <qt>/scratch/report/kit/work/fresh/qtbase $BOX_RO; do ro+=(--ro-bind "$d" "$d"); done
exec bwrap --unshare-net --unshare-ipc --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs /home --tmpfs /run "${ro[@]}" --bind "$F" "$F" --chdir "$PWD" --setenv HOME "$F/home" "$@"
