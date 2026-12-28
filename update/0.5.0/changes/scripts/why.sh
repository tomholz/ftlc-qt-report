#!/bin/bash
# why.sh <tree> [switches]: how often each header is read in the Widgets program with the memo, and why it was read again (instrumented copy in work/dbg-<time>)
cd "$(dirname "$0")/.."; d=work/dbg-$(date +%s); mkdir $d; cp -r $1/src $d/; shift; python3 - $d <<'P'
import sys
p=sys.argv[1]+'/src/front/preprocess.cpp'; s=open(p).read()
def sub(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
sub("        file_reads.clear(), read_deps.clear(), read_nested",'        if (const char* f = getenv("X_WHY")) if (read_file.size() > 9) { FILE* o = fopen(f, "w"); for (auto& [k, v] : why) fprintf(o, "%u %s\\n", v, k.c_str()); fclose(o); }\n        file_reads.clear(), read_deps.clear(), read_nested')
sub("    void exact_close() {\n        note_plain();","""    UnorderedMap<String, u32> why;
    String fn(u32 id) const { const LineMapEntry* e = line_map_find(line_map(), program_files->first_line[program_files->id_file[id]]); return e ? String(e->file) : String("?"); }
    void exact_close() {
        note_plain();
        bool st = open_reads.back().state_from < dst->size() && token_state(TokenSpan(dst->data() + open_reads.back().state_from, dst->size() - open_reads.back().state_from), nullptr, true) != 1;
        { OpenRead& q = open_reads.back(); bool in = q.internal || read_internal(q.n);
          why[fn(read_file[q.n]) + (exact_empty.contains(q.n) ? " empty" : !q.kept ? " unkept" : st ? " state" : q.tainted && in ? " tainted-internal" : in ? " internal-kept" : q.tainted ? " tainted-kept" : " kept")]++; }""")
sub("        for (u32 m : t.bound)\n            if (exact_read_of.of(read_file[m]) != m) return false;",'        for (u32 m : t.bound)\n            if (exact_read_of.of(read_file[m]) != m) return ++why["BOUND " + fn(read_file[t.n]) + " by " + fn(read_file[m]) + (exact_read_of.of(read_file[m]) ? exact_read_of.of(read_file[m]) == t.n ? " self" : exact_empty.contains(m) ? " mempty" : " other " + std::to_string(m) + "!=" + std::to_string(exact_read_of.of(read_file[m])) + " t" + std::to_string(t.n) + " unit" + std::to_string(unit) : " none")], false;')
open(p,'w').write(s)
P
scripts/build.sh $PWD/$d; env FTLC_HDRMEMO=1 "$@" X_WHY=$PWD/work/why.txt CAP=8G flock ../../bc/big.lock python3 ../../bc/integrate/apprun.py $d/build/ftlc ../../cache/w6.json $PWD/work/dbgout 2>&1 | grep -a '^rc\|error\|MEM lexed'
sort -rn work/why.txt | sed 's,<qt>/,,g;s,/usr/lib/[^ ]*/,,g;s,qtbase/src/,,g' | head -${TOP:-45}; grep -v BOUND work/why.txt | awk '{n+=$1; k[$3" "$4]+=$1} END{print n; for(i in k) print k[i],i}'
