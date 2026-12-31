# sourced: SW = every switch of "everything"; row <name> sets F (compiler) and E (switches)
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
row(){ local V=<qt>/scratch/report/v0510/work O=<qt>/scratch/report/v059/work; E=
  case $1 in
    rel510) F=<qt>/ftlc-0.5.10/ftlc;; rel59) F=<qt>/ftlc-0.5.9/ftlc;;
    min510) F=$V/six/build/ftlc;; b510) F=$V/baseline/build/ftlc;;
    off510) F=$V/everything/build/ftlc;; e510) F=$V/everything/build/ftlc E=$SW;;
    only-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep "^${1#only-}=");;
    not-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep -v "^${1#not-}=" | tr '\n' ' ');;
    b59) F=$O/baseline/build/ftlc;; e59) F=$O/everything/build/ftlc E=$SW;;
    *) echo "no row $1"; return 1;; esac; }
