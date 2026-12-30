# sourced: SW = every switch of "everything"; row <name> sets F (compiler) and E (switches)
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
row(){ local V=<qt>/scratch/report/v057/work O=<qt>/scratch/report/v056/work; E=
  case $1 in
    rel57) F=<qt>/ftlc-0.5.7/ftlc;; rel56) F=<qt>/ftlc-0.5.6/ftlc;;
    min57) F=$V/six/build/ftlc;; b57) F=$V/baseline/build/ftlc;;
    off57) F=$V/everything/build/ftlc;; e57) F=$V/everything/build/ftlc E=$SW;;
    only-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep "^${1#only-}=");;   # one switch
    not-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep -v "^${1#not-}=" | tr '\n' ' ');;   # all but one
    b56) F=$O/baseline/build/ftlc;; scan56) F=$O/scanfix/build/ftlc;; e56) F=$O/everything/build/ftlc E=$SW;;
    *) echo "no row $1"; return 1;; esac; }
