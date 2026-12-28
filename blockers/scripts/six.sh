#!/bin/bash
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# each of the six fixes left out in turn: the Widgets program
B=$(cd $(dirname $0)/..; pwd); for g in 183 119 116 116c 125; do H=12 $B/scripts/widgets.sh six-no-$g $B/work/v/six-no-$g/build/ftlc.six-no-$g; done > $B/raw/six-minus-one-widgets.txt
