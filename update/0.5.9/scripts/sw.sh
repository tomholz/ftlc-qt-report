# sourced: SW = every switch of "everything"; row <name> sets F (compiler) and E (switches)
SW="FTLC_HDRMEMO=1 FTLC_FAST_OPS=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_ACCESS=1 FTLC_X_ARMS=1 FTLC_LATE_WIDE=1 FTLC_FAST_LINK=1 FTLC_LAZYALL=3 FTLC_FAST_COAWAIT=1 FTLC_AUTO_MEMO=1 FTLC_MEM_ARMS=1 FTLC_MEM_LOWER=1 FTLC_MEM_INIT=1"
row(){ local V=<qt>/scratch/report/v059/work O=<qt>/scratch/report/v057/work; E=
  case $1 in
    rel59) F=<qt>/ftlc-0.5.9/ftlc;; rel57) F=<qt>/ftlc-0.5.7/ftlc;;
    min59) F=$V/six/build/ftlc;; b59) F=$V/baseline/build/ftlc;;
    off59) F=$V/everything/build/ftlc;; e59) F=$V/everything/build/ftlc E=$SW;;
    dead59) F=$V/evdead/build/ftlc E=$SW;;   # everything with the dead branch of the 0.5.7 patch
    fix57) F=$V/e57fix/build/ftlc E=$SW;;   # the published 0.5.7 everything patch with its dead branch repaired
    qt59) F=$V/everything/build/ftlc E=$SW;;   # everything on, and one `static` less in Qt (qbytearrayalgorithms.h); see run.sh, session.sh
    qtb59) F=$V/baseline/build/ftlc;;
    only-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep "^${1#only-}=");;   # one switch
    not-*) F=$V/everything/build/ftlc; E=$(tr ' ' '\n' <<<"$SW" | grep -v "^${1#not-}=" | tr '\n' ' ');;   # all but one
    b57) F=$O/baseline/build/ftlc;; scan57) F=$O/scanfix/build/ftlc;; e57) F=$O/everything/build/ftlc E=$SW;;
    *) echo "no row $1"; return 1;; esac; }
