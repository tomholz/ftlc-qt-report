# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# source sw.sh: the switch sets of the ladder and the compilers they go with (T = work/t)
T=${T:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/work/t}
S0413="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_SIG=1 FTLC_FAST_LINK=1"
GL="FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1"; MM="FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
row(){ # row <name>: sets F (compiler) and E (switches)
  case $1 in
  old) F=$QT_ROOT/scratch/ftlcfix28/build/ftlc.p28 E="X=1";;                 # the earlier "fixed" compiler
  base) F=$T/base/build/ftlc E="X=1";;
  six) F=$T/../six/build/ftlc E="X=1";;                                    # clean 0.4.28 + only the six fixes that the Widgets program needs
  l1) F=$T/all/build/ftlc E="$S0413 FTLC_LAZYALL=2";;                      # patches 04-13 (11 is FTLC_LAZYALL=2)
  l2) F=$T/all/build/ftlc E="$S0413 FTLC_LAZYALL=3";;                      # + 14 delayed bodies
  l3) F=$T/allp/build/ftlc E="$S0413 FTLC_LAZYALL=3 $GL";;                 # + co_await, auto memo, pack element
  l4) F=$T/allp/build/ftlc E="$S0413 FTLC_LAZYALL=3 $GL $MM";;             # + memory prototypes = everything on
  l5) F=$T/allp/build/ftlc E="$S0413 FTLC_LAZYALL=3 $GL $MM FTLC_X_LEVEL=0";;
  l4s) F=$T/allp/build/ftlc E="$S0413 FTLC_LAZYALL=2 $GL $MM";;            # everything except delayed bodies
  l4a) F=$T/allp/build/ftlc E="$S0413 FTLC_LAZYALL=3 $GL FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1";;  # everything except thunk sharing
  off) F=$T/all/build/ftlc E="X=1";; offp) F=$T/allp/build/ftlc E="X=1";;  # pack element alone is offp: it has no switch
  coaw) F=$T/all/build/ftlc E="FTLC_FAST_COAWAIT=1";;
  memo) F=$T/all/build/ftlc E="FTLC_AUTO_MEMO=1";;
  glaze) F=$T/allp/build/ftlc E="FTLC_AUTO_MEMO=1";;
  arms) F=$T/all/build/ftlc E="FTLC_MEM_ARMS=1";;
  lower) F=$T/all/build/ftlc E="FTLC_MEM_LOWER=1";;
  init) F=$T/all/build/ftlc E="FTLC_MEM_INIT=1";;
  *) echo "no row $1"; exit 1;; esac; }
