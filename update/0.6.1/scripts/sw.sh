# sourced: SW = every switch of "everything"; row <name> sets F (compiler) and E (switches)
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
row(){ local V=<qt>/scratch/report/v061/work O=<qt>/scratch/report/v0511/work; E=
  case $1 in
    cuda61) F=<qt>/scratch/dl-0.6.1/cuda/ftlc;;
    rel61) F=<qt>/ftlc-0.6.1/ftlc;; rel511) F=<qt>/ftlc-0.5.11/ftlc;;
    min61) F=$V/six/build/ftlc;; b61) F=$V/baseline/build/ftlc;;
    off61) F=$V/everything/build/ftlc;; e61) F=$V/everything/build/ftlc E=$SW;;
    only-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep "^${1#only-}=");;
    not-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep -v "^${1#not-}=" | tr '\n' ' ');;
    b511) F=$O/baseline/build/ftlc;; e511) F=$O/everything/build/ftlc E=$SW;;
    *) echo "no row $1"; return 1;; esac; }
