#!/bin/bash
# coreplug.sh [VAR=value...]: build and run the QtCore demo (work/core-plug-on.cmd.json) with the compiler that has the plugins
P=<qt>/scratch/report/plugins; cd $P/w/build
python3 -c "import json;print('\0'.join(json.load(open('$P/work/core-plug-on.cmd.json'))),end='\0')" | env "$@" FTLC_NOCACHE=1 QT_MOC=$P/w/build/host/bin/moc xargs -0 systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 /usr/bin/time -f "%e s %M KB" && $P/work/core-plug-on
