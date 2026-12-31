#!/bin/bash
# qt-row.sh <round>...: application row qt59: everything on, with `static` removed at one place of Qt (toIntegral in qbytearrayalgorithms.h). The changed copy
# is found first through an extra include folder; the precompiled objects keep the original header. Run after session.sh with e59 rows beside it.
cd "$(dirname "$0")/.."; for r; do XF="-I$PWD/work/ovinc" scripts/run.sh app $r qt59; scripts/run.sh app x$r e59; done
