cd <qt>/scratch/forkbuild/instant/pf/w/s1; F=<qt>/scratch/forkbuild/instant/pf/build/ftlc
rm -rf plain plain.ftlc snap snap.ftlc cnt.txt; export FTLC_PREFIX_LOG=1 FTLC_COUNT=$PWD/cnt.txt
git -C /nonexistent status 2>/dev/null; cp a.cpp a.cpp.orig; cp p.h p.h.orig
B="$F --separate -std=c++23 -O2 --prefix-server --prefix=p.h a.cpp b.cpp"
echo "== 1 first build"; $B -o snap --time && ./snap
ls snap.ftlc | grep prefix; pid=$(cat snap.ftlc/prefix-*.pid); echo "server pid $pid"; grep -E "^(Rss|Pss|Private_Dirty|Private_Clean|Shared_Clean|Shared_Dirty):" /proc/$pid/smaps_rollup | tr '\n' ' '; echo
echo "== 2 nothing changed"; $B -o snap --time && ./snap
echo "== 3 edit a.cpp"; echo "int extra_fn() { return 7; }" >> a.cpp; $B -o snap --time && ./snap
echo "== 4 edit both"; echo "// x" >> a.cpp; echo "// y" >> b.cpp; $B -o snap --time && ./snap
echo "== 5 error in a.cpp"; echo "int broken( { return 7; }" >> a.cpp; $B -o snap --time; echo "rc $?"
cp a.cpp.orig a.cpp; echo "int extra_fn() { return 7; }" >> a.cpp; echo "// x" >> a.cpp
echo "== 6 fixed"; $B -o snap --time && ./snap
echo "== 7 edit prefix p.h"; echo "inline int thrice(int x) { return 3 * x; }" >> p.h; $B -o snap --time && ./snap
pid2=$(cat snap.ftlc/prefix-*.pid); echo "server pid now $pid2 (was $pid)"; sleep 0.5; kill -0 $pid 2>/dev/null && echo "old server still alive" || echo "old server gone"
echo "== 8 edit a.cpp again"; echo "// z" >> a.cpp; $B -o snap --time && ./snap
echo "== plain reference"; FTLC_PREFIX=plain $F --separate -std=c++23 -O2 --prefix-server --prefix=p.h a.cpp b.cpp -o plain && ./plain
for f in plain.ftlc/*.o; do cmp $f snap.ftlc/$(basename $f) && echo same $f; done
kill $pid2; sleep 0.2; kill -0 $pid2 2>/dev/null && echo "server still alive" || echo "server stopped"
cp a.cpp.orig a.cpp; cp p.h.orig p.h; cat cnt.txt | cut -c1-150
