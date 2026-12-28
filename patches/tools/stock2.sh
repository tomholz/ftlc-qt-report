#!/bin/bash
# stock2.sh: more programs for stock.sh's table (hidden friend operators)
P=$(cd "$(dirname "$0")/.." && pwd); eval "$(sed '/^d=\$(gen ops/,$d' $P/tools/stock.sh)"
echo "-- friend operator<< of 3000 classes"; d=$(gen hfr2 stream 3000 6000); trio HFR FTLC_LAZYALL=2 $d a.cpp; trio INDEX FTLC_FAST_OPS=1 $d a.cpp; trio MEMO FTLC_FAST_OPMEMO=1 $d a.cpp
