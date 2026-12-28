#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
B=$(cd $(dirname $0)/..; pwd)
tr " " "\n" <<< "183 119 116c 125 116 138 169 211 216 fp 168 190 188 212 213 214 184 152 122 185 125a initlist 121 202 151 186 203 203b mem 139" | xargs -P2 -I{} $B/scripts/widgets.sh no-{} $B/work/v/no-{}/build/ftlc.no-{} > $B/raw/loo-widgets.txt
