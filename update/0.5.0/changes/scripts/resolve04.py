# resolve04.py: settles the conflicts of the header memo by hand and adds the 0.5.0 reuse conditions to it. Run once after step.sh 04.
import re,sys,os
W=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'work/n/04/src/front/')
C=re.compile(r'<<<<<<< 0\.5\.0\n(.*?)\|\|\|\|\|\|\| before\n(.*?)=======\n(.*?)>>>>>>> change\n',re.S)
def settle(f,L):
    s=open(W+f).read(); n=len(C.findall(s)); assert n==len(L),(f,n)
    it=iter(L); s=C.sub(lambda m: next(it)(m[1],m[3]),s); return s
def sub(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a); return s.replace(a,b)
s=settle('include_expand.cpp',[lambda a,b:a])
s=sub(s,'read_guard = &read_guard_in;','read_guard = &read_guard_in, late_guard = &late_guard_in;')
open(W+'include_expand.cpp','w').write(s)
s=settle('preprocess.cpp',[
 lambda a,b:a.replace('            append_tokens','            if (exact && t.kind == Tok::Ident && !open_reads.empty()) note_plain_name(t.sym);\n            append_tokens'),
 lambda a,b:a+b.replace('        u32 kw = 0;\n','        u32 kw = 0;\n        bool tainted = false, internal = false;  // relies on a read that is not kept; holds internal functions of a file without a guard\n'),
 lambda a,b:'        if (exact) return ask_tests(j, def_only);\n'+a,
 lambda a,b:a.split('\n')[0]+'\n'+b.split('            if (ends &&')[0]+'\n'.join(a.split('\n')[1:]),
 lambda a,b:'        if (!declared.empty()) return 2;\n'+a,
 lambda a,b:a+b])
# exact mode: same tests as open_read, plain_read and close_read, but only the read itself is dropped: a header around it records the #include, and a replay
# fails there unless this unit has read the inner header already
a=s.index('    void exact_open(u32 file) {'); b=s.index('    bool sharing() const {',a)
s=s[:a]+'''    UnitReads exact_read_of;   // in this unit: file id to its read
    UnorderedSet<u32> exact_tainted;  // reads that are not kept, or rely on one that is not
    void taint_by(u32 id) {
        if (open_reads.empty()) return;
        u32 n = exact_read_of.of(id);
        if (n && (exact_tainted.contains(n) || std::ranges::any_of(open_reads, [&](const OpenRead& r) { return r.n == n; })))
            open_reads.back().tainted = true;
    }
    void exact_open(u32 file) {
        if (!memoizable(file)) {
            if (open_reads.empty()) return plain_read(file);
            bool kept = false;
            Vec<u8> was;
            for (OpenRead& r : open_reads) was.push_back(r.kept);
            plain_read(file);  // drops every open read
            kept = open_reads.back().kept;
            for (usize k = 0; k + 1 < was.size(); ++k) open_reads[k].kept = was[k];
            if (kept && file_is_internal(program_files->id[file])) open_reads.back().internal = true;
            return;
        }
        note_plain();
        auto n = u32(read_file.size());
        u32 id = program_files->id[file];
        read_file.push_back(id), read_parent.push_back(open_reads.empty() ? 0 : open_reads.back().n), read_guard_sym.push_back(0);
        open_reads.push_back({{}, {}, {}, {}, {}, n, 0, frames.size() + 1, 0, include_ctx, !kw_unknown, next_counter});
        open_reads.back().kw = kw_env();
        open_reads.back().pushes = pushed_macros.size();
        open_reads.back().state_from = file_state_of(file) == 1 ? ~usize{0} : dst->size();
        exact_read_of[id] = n;
        unit_reads_all.insert(n);
    }
    void exact_close() {
        note_plain();
        if (usize b = open_reads.back().state_from; b < dst->size() && token_state(TokenSpan(dst->data() + b, dst->size() - b)) != 1)
            open_reads.back().kept = false;
        OpenRead r = std::move(open_reads.back());
        open_reads.pop_back();
        if (pushed_macros.size() != r.pushes) r.kept = false;
        if (r.tainted && (r.internal || read_internal(r.n))) r.kept = false;
        if (!r.kept || r.tainted) {
            exact_tainted.insert(r.n);
            if (!open_reads.empty()) open_reads.back().tainted = true;
        }
        if (!r.kept) return;
        Vec<Shared<Trace>>& all = traces[read_file[r.n]];
        u32 ctx = ctx_id(r.ctx);
        auto same = [&](const Ev& a, const Ev& b) {
            return a.k == b.k && a.a == b.a && (a.b == b.b || (a.k == EvDefine && macro_value(&traced[a.b]) == macro_value(&traced[b.b])));
        };
        for (const Shared<Trace>& t : all)
            if (t->ctx == ctx && t->kw == r.kw && t->ev.size() == r.ev.size() && std::equal(t->ev.begin(), t->ev.end(), r.ev.begin(), same)) return;
        if (all.size() < 32) all.insert(all.begin(), std::make_shared<Trace>(Trace{std::move(r.ev), ctx, r.n, r.kw, kw_env()}));
    }
'''+s[b:]
s=sub(s,'''    bool read_internal(u32 n) {
        u32 id = read_file[n];
''','''    bool read_internal(u32 n) { return file_is_internal(read_file[n]); }
    bool file_is_internal(u32 id) {
''')
s=sub(s,'        if (skipped(file)) return false;\n        if (!memoize) return true;\n','        if (skipped(file)) return taint_by(program_files->id[file]), false;\n        if (!memoize) return true;\n')
s=sub(s,'        undo.clear();\n        return !hit;','        undo.clear();\n        if (hit) taint_by(program_files->id[file]);\n        return !hit;')
s=sub(s,'        if (unit_reads_all.insert(t.n).second) undo.push_back({2, t.n, false, {}, 0});\n        return true;','''        if (unit_reads_all.insert(t.n).second) undo.push_back({2, t.n, false, {}, 0});
        u32& at = exact_read_of[read_file[t.n]];
        undo.push_back({4, read_file[t.n], false, {}, at}), at = t.n;
        return true;''')
s=sub(s,'            else if (u.k == 3) next_counter = u.was;','            else if (u.k == 3) next_counter = u.was;\n            else if (u.k == 4) exact_read_of[u.a] = u32(u.was);')
s=sub(s,'        u8 k;  // 0 macro, 1 once, 2 read, 3 counter','        u8 k;  // 0 macro, 1 once, 2 read, 3 counter, 4 read of a file')
s=sub(s,'unit_files.clear(), unit_read_of.clear(), shadows','unit_files.clear(), unit_read_of.clear(), exact_read_of.clear(), shadows')
open(W+'preprocess.cpp','w').write(s)
# An internal function is bound to what the headers inside gave when it was first read, so such a header is reused only where the same reads are in the file.
s=open(W+'preprocess.cpp').read()
s=sub(s,'        bool tainted = false, internal = false;','        Vec<u32> inside;  // the reads of the headers it includes\n        bool tainted = false, internal = false;')
s=sub(s,'''    void taint_by(u32 id) {
        if (open_reads.empty()) return;
        u32 n = exact_read_of.of(id);
''','''    UnorderedSet<u32> exact_empty;    // reads that began with their guard defined
    UnorderedMap<u32, Vec<u32>> exact_inside;
    Vec<u32> all_inside(const Vec<u32>& from) {
        Vec<u32> work = from, all;
        UnorderedSet<u32> seen;
        while (!work.empty()) {
            u32 m = take_back(work);
            if (u32 u = exact_read_of.of(read_file[m])) m = u;  // a kept read may name reads of another file
            if (!seen.insert(m).second) continue;
            all.push_back(m);
            if (auto it = exact_inside.find(m); it != exact_inside.end()) work.insert(work.end(), it->second.begin(), it->second.end());
        }
        sort(all);
        return all;
    }
    void taint_by(u32 id) {
        if (open_reads.empty()) return;
        u32 n = exact_read_of.of(id);
        if (n) open_reads.back().inside.push_back(n);
''')
s=sub(s,'''        if (n && (exact_tainted.contains(n) || std::ranges::any_of(open_reads, [&](const OpenRead& r) { return r.n == n; })))
            open_reads.back().tainted = true;
''','''        if (n && exact_tainted.contains(n)) open_reads.back().tainted = true;
        if (n)
            for (const OpenRead& r : open_reads)  // an include cycle: what that header has included so far
                if (r.n == n && &r != &open_reads.back()) {
                    open_reads.back().tainted |= r.tainted;
                    open_reads.back().inside.insert(open_reads.back().inside.end(), r.inside.begin(), r.inside.end());
                }
''')
s=sub(s,'''        open_reads.push_back({{}, {}, {}, {}, {}, n, 0, frames.size() + 1, 0, include_ctx, !kw_unknown, next_counter});
        open_reads.back().kw''','''        u32 g = read_guard_of(file).sym;
        bool empty = g && is_defined(g);
        if (empty) exact_empty.insert(n), taint_by(id);
        else if (!open_reads.empty()) open_reads.back().inside.push_back(n);
        open_reads.push_back({{}, {}, {}, {}, {}, n, 0, frames.size() + 1, 0, include_ctx, !kw_unknown, next_counter});
        open_reads.back().kw''')
s=sub(s,'        exact_read_of[id] = n;\n','        if (!empty || !exact_read_of.of(id)) exact_read_of[id] = n;\n')
s=sub(s,'        if (r.tainted && (r.internal || read_internal(r.n))) r.kept = false;\n','''        bool internal = r.internal || read_internal(r.n);
        if (r.tainted && internal) r.kept = false;
        Vec<u32> bound = r.kept && internal ? all_inside(r.inside) : Vec<u32>();
        if (!r.inside.empty()) exact_inside[r.n] = std::move(r.inside);
''')
s=sub(s,'r.n, r.kw, kw_env()}));','r.n, r.kw, kw_env(), std::move(bound)}));')
s=sub(s,'        u32 kw, kw_end;  // see kw_env\n','        u32 kw, kw_end;  // see kw_env\n        Vec<u32> bound;  // for a header with internal functions: the reads inside\n')
s=sub(s,'        u32& at = exact_read_of[read_file[t.n]];\n        undo.push_back({4, read_file[t.n], false, {}, at}), at = t.n;\n','        for (u32 m : t.bound)\n            if (exact_read_of.of(read_file[m]) != m) return false;\n')
s=sub(s,'        if (!plain_ok(t.n) || kw_env() != t.kw) return false;\n','''        if (!plain_ok(t.n) || kw_env() != t.kw) return false;
        if (u32& at = exact_read_of[read_file[t.n]]; !at || !exact_empty.contains(t.n))  // before its headers, for include cycles
            undo.push_back({4, read_file[t.n], false, {}, at}), at = t.n;
''')
s=sub(s,'t->kw == r.kw && t->ev.size()','t->kw == r.kw && t->bound == bound && t->ev.size()')
open(W+'preprocess.cpp','w').write(s)
# Unnamed namespaces: 0.5.0 reads a header with one again in every file. Here such a header is kept if the tokens it gave show that the namespace holds no state of the file.
s=open(W+'preprocess.cpp').read()
s=sub(s,'    u8 token_state(TokenSpan s, bool* internal = nullptr) {','''    // After `namespace {`: only types, aliases, constants, functions with bodies, and no static variable in them that can change?
    static bool holds_no_state(TokenSpan s, usize k) {
        static const u32 s_union = interner().intern("union"), s_assert = interner().intern("static_assert"),
                         s_tl = interner().intern("thread_local"), s_tl2 = interner().intern("__thread"), s_tl3 = interner().intern("_Thread_local");
        auto per_thread = [](const Token& t) { return t.kind == Tok::Ident && (t.sym == s_tl || t.sym == s_tl2 || t.sym == s_tl3); };
        auto close = [&](usize a) {  // the bracket that ends the block opened at a
            usize depth = 0;
            for (; a < s.size(); ++a)
                if (s[a].kind == Tok::LBrace) ++depth;
                else if (s[a].kind == Tok::RBrace && --depth == 0) break;
            return a;
        };
        while (k < s.size() && s[k].kind != Tok::RBrace) {
            Tok first = s[k].kind;
            bool asserts = first == Tok::Ident && s[k].sym == s_assert;
            usize from = k, parens = 0;
            if (first == Tok::KwTemplate && k + 1 < s.size() && s[k + 1].kind == Tok::Lt)
                for (int angle = 0; ++k < s.size();) {
                    Tok t = s[k].kind;
                    if (t == Tok::LParen) ++parens;
                    else if (t == Tok::RParen && parens) --parens;
                    else if (parens) continue;
                    else if (t == Tok::Semi || t == Tok::LBrace) return false;
                    angle += t == Tok::Lt ? 1 : t == Tok::Gt ? -1 : t == Tok::Shr ? -2 : 0;
                    if (angle <= 0) { ++k; break; }
                }
            parens = 0;
            bool type = false, is_const = false, call = false, init = false;
            for (; k < s.size(); ++k) {
                Tok t = s[k].kind;
                if (t == Tok::LParen) call |= !init, ++parens;
                else if (t == Tok::RParen && parens) --parens;
                else if (parens) continue;
                else if (t == Tok::Assign) init = true;
                else if (t == Tok::KwStruct || t == Tok::KwClass || (t == Tok::Ident && s[k].sym == s_union) || t == Tok::KwEnum) type = true;
                else if (t == Tok::KwConst || t == Tok::KwConstexpr) is_const = true;
                else if (t == Tok::Star && !init) is_const = false;
                else if (per_thread(s[k]) || t == Tok::KwNamespace || t == Tok::KwExtern) return false;
                else if (t == Tok::Semi || t == Tok::LBrace || t == Tok::RBrace) break;
            }
            if (k >= s.size() || s[k].kind == Tok::RBrace) return false;
            if (s[k].kind == Tok::Semi) {
                bool forward = type && k == from + 2;
                if (!forward && first != Tok::KwUsing && first != Tok::KwTypedef && !asserts && (call || !is_const)) return false;
                ++k;
                continue;
            }
            usize end = close(k), depth = 0;
            bool cls = type && !call && !init;
            if (!cls && !call && !is_const) return false;
            for (usize j = k; j < end; ++j) {
                if (s[j].kind == Tok::LBrace) ++depth;
                else if (s[j].kind == Tok::RBrace) --depth;
                else if (per_thread(s[j])) return false;
                else if (s[j].kind == Tok::KwStatic) {
                    bool fixed = false;
                    usize e = j;
                    for (; e < end; ++e) {
                        Tok t = s[e].kind;
                        if (t == Tok::KwConst || t == Tok::KwConstexpr) fixed = true;
                        else if (t == Tok::Star) fixed = false;
                        else if (t == Tok::Semi || t == Tok::Assign || t == Tok::LBrace || t == Tok::LParen) break;
                    }
                    if (!fixed && !(cls && depth == 1 && e < end && s[e].kind == Tok::LParen)) return false;
                }
            }
            k = end + 1;
            if (cls || !call) {
                if (k >= s.size() || s[k].kind != Tok::Semi) return false;
                ++k;
            }
        }
        return k < s.size();
    }
    // produced: s is what a header gave, not its text
    u8 token_state(TokenSpan s, bool* internal = nullptr, bool produced = false) {''')
s=sub(s,'s[k + 1].kind == Tok::LBrace) unnamed = true;','s[k + 1].kind == Tok::LBrace) unnamed |= !produced || !holds_no_state(s, k + 2);')
s=sub(s,'''dst->size() - b)) != 1)
            open_reads.back().kept = false;''','''dst->size() - b), nullptr, true) != 1)
            open_reads.back().kept = false;''')
s=sub(s,'''            if (open_reads.empty()) return plain_read(file);
''','''            if (open_reads.empty()) return plain_read(file);
            if (file_state_of(file) == 3) {  // judged by its tokens when the header around it ends
                open_reads.back().internal = true;
                open_reads.back().state_from = min(open_reads.back().state_from, dst->size());
                return;
            }
''')
open(W+'preprocess.cpp','w').write(s)
# A constant at namespace scope is a file's own as well: its value may come from a header inside.
def consts(s):
    s=sub(s,'''            if (exact && is_static && call && proto && parens == 0 && !inside) {''','''            if (exact && internal && t == Tok::Assign && parens == 0 && !inside && is_const && !inl) *internal = true;
            if (exact && is_static && call && proto && parens == 0 && !inside) {''')
    return s
s=consts(open(W+'preprocess.cpp').read()); open(W+'preprocess.cpp','w').write(s)
