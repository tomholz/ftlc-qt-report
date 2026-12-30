# sourced: SW = every switch of "everything"; row <name> sets F (compiler) and E (switches)
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
row(){ local V=<qt>/scratch/report/v056/work; E=
  case $1 in
    rel56) F=<qt>/ftlc-0.5.6/ftlc;; rel55) F=<qt>/ftlc-0.5.5/ftlc;;
    min56) F=$V/six/build/ftlc;; b56) F=$V/baseline/build/ftlc;; scan56) F=$V/scanfix/build/ftlc;;
    off56) F=$V/everything/build/ftlc;; e56) F=$V/everything/build/ftlc E=$SW;;
    b55) F=$V/old/baseline/build/ftlc;; scan55) F=$V/old/scanfix/build/ftlc;; e55) F=$V/old/everything/build/ftlc E=$SW;;
    *) echo "no row $1"; return 1;; esac; }
