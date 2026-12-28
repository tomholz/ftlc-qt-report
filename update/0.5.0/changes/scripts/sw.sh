# source sw.sh: the compilers and switches that run.sh measures. row <name>: sets F (compiler) and E (environment)
V=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
row(){ case $1 in
  base) F=$V/../baseline/work/base/build/ftlc E="X=1";;  # 0.5.0 baseline
  dbase) F=$V/work/n/04/build/ftlc E="X=1";;
  dmemo) F=$V/work/n/04/build/ftlc E="FTLC_HDRMEMO=1";;
  *) echo "no row $1"; exit 1;; esac; }
S0413="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1"
GL="FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1"; MM="FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
A=$V/work/n/amemo/build/ftlc P=$V/work/n/pack/build/ftlc   # every change; P also has the pack-element change, which is library source and has no switch
row(){ F=$A; case $1 in
  base) F=$V/../baseline/work/base/build/ftlc E="X=1";;        # 0.5.0 baseline
  off) E="X=1";;
  l1) E="$S0413 FTLC_LAZYALL=2";;                              # + speed changes 04 to 13 (without 12)
  l2) E="$S0413 FTLC_LAZYALL=3";;                              # + delayed bodies
  l3) F=$P E="$S0413 FTLC_LAZYALL=3 $GL";;                     # + co_await, auto variable memo, pack element
  l4) F=$P E="$S0413 FTLC_LAZYALL=3 $GL $MM";;                 # + memory changes = everything on
  l4s) F=$P E="$S0413 FTLC_LAZYALL=2 $GL $MM";;                # everything on except delayed bodies
  memo) E="FTLC_HDRMEMO=1";;   ops) E="FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1";;   coaw) E="FTLC_FAST_COAWAIT=1";;
  arms) E="FTLC_MEM_ARMS=1";;  lower) E="FTLC_MEM_LOWER=1";;   init) E="FTLC_MEM_INIT=1";;
  auto) E="FTLC_AUTO_MEMO=1";; pack) F=$P E="X=1";;            lazy) E="FTLC_LAZYALL=3";;
  access) E="FTLC_FAST_ACCESS=1";; xarms) E="FTLC_X_ARMS=1";; wide) E="FTLC_LATE_WIDE=1";; link) E="FTLC_FAST_LINK=1";; hidden) E="FTLC_LAZYALL=2";;
  old4) F=$V/../final/work/t/allp/build/ftlc E="$S0413 FTLC_FAST_SIG=1 FTLC_LAZYALL=3 $GL $MM";;   # 0.4.28 everything on
  oldbase) F=$V/../final/work/t/base/build/ftlc E="X=1";;
  *) echo "no row $1"; exit 1;; esac; }
