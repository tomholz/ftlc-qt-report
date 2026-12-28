# source levers.sh: OPS = operator lookup levers, NOLAZY = all levers without delayed bodies, ALL = with them (clean builds, -O3)
export OPS="FTLC_FAST_OPS=1 FTLC_FAST_SCRATCH=1 FTLC_FAST_LINK=1 FTLC_FAST_OPMEMO=1 FTLC_FAST_SIG=1 FTLC_FAST_ACCESS=1 FTLC_LATE_WIDE=1"
export NOLAZY="$OPS FTLC_HDRMEMO=1 FTLC_X_ARMS=1"; export ALL="$NOLAZY FTLC_LAZYALL=3"
