exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
P='front/parser.h'
sub(P,'''    void* more_arg = nullptr;
''','''    void* more_arg = nullptr;
    // Compile server. scout: called where the C++ files that will not change end. It forks; the copy goes on and finishes a
    // first program (false), and the original gets the functions whose bodies that program needed (true).
    bool (*scout)(void*, Vec<void*>& needed) = nullptr;
    // Called before the files that may change. It returns in a new copy for each build, and gives `learn` what a build needed.
    void (*serve)(void*, void (*learn)(void*, const Vec<void*>&), void* parser) = nullptr;
    bool (*at_tail)(void*) = nullptr;
    void (*report)(void*, const Vec<void*>& needed) = nullptr;
''')
I='front/parser_impl.h'
sub(I,'''    bool tail_open_ = false;
''','''    void end_cxx_group(const Vec<void*>& needed);
    static void learn(void* self, const Vec<void*>& needed);
    int server_stage_ = 0;
    usize fork_mark_ = 0;       // arena mark at the fork; 0: not in a copy
    Vec<void*> bodies_done_;    // functions of the original whose bodies this copy analysed
''')
F='front/parser.cpp'
s=open(F).read(); a=s.index('    if (!tail_open_) {'); b=s.index('    Vec<Token> t;\n    if (!parse_setup.more(parse_setup.more_arg, t)) {')
s=s[:a]+'''    if (server_stage_ == 0) {
        server_stage_ = 1;
        Vec<void*> needed;
        usize mark = arena().mark();
        if (parse_setup.scout(parse_setup.more_arg, needed)) end_cxx_group(needed);
        else fork_mark_ = mark, server_stage_ = 2;
    }
    if (server_stage_ == 1 && parse_setup.at_tail(parse_setup.more_arg)) {
        server_stage_ = 2;
        reopen_group();
        if (lazy_all_) settle_bodies();
        stamp("server: ready");
        fork_mark_ = arena().mark();
        parse_setup.serve(parse_setup.more_arg, &Parser::learn, this);
    }
'''+s[b:]
s=s.replace('''bool Parser::more_files() {
''','''// Compile server: C files follow, and more C++ files after them. Does what end_translation_unit does at the last C++ file.
void Parser::end_cxx_group(const Vec<void*>& needed) {
    for (void* f : needed) use(static_cast<Func*>(f));
    stamp("server: told what the first program needs");
    if (!lazy_all_) return drain_lazy();
    settle_bodies();
    stamp("server: bodies analysed");
    if (!unit_langs_ || lang_at(pos_)) return;
    group_views_.push_back({}), leave_unit_tables(group_views_.back(), true);
    for (auto& [key, t] : tu_tags_)
        if (auto it = tags_.find(key); it != tags_.end() && it->second == t) tags_.erase(it);
    tu_tag_pos_.clear(), tu_local_.clear(), tu_tags_.clear();
    for (usize k = 1; k < nss_.size(); ++k)
        if (nss_[k].sym == 0) {
            unnamed_inl_[u32(k)] = nss_[k].inl;
            nss_[k].sym = interner().intern("(tu" + std::to_string(tu_count_) + "-anonymous" + std::to_string(k) + ")");
            nss_[k].inl = false;
            group_views_.back().unnamed.push_back(u32(k));
        }
    forget_all_lookups();
    set_lang(false);
}

void Parser::learn(void* self, const Vec<void*>& needed) {
    auto* p = static_cast<Parser*>(self);
    for (void* f : needed) p->use(static_cast<Func*>(f));
    if (p->lazy_all_) p->settle_bodies();
    else p->drain_lazy();
    p->fork_mark_ = arena().mark();
}

bool Parser::more_files() {
''',1)
s=s.replace('''    stamp("  parser: end of program done");
''','''    stamp("  parser: end of program done");
    if (parse_setup.report) parse_setup.report(parse_setup.more_arg, bodies_done_);
''',1)
open(F,'w').write(s)
sub('front/sema_templates.cpp','''void Parser::parse_lazy_body(Func* f) {
''','''void Parser::parse_lazy_body(Func* f) {
    if (fork_mark_ && arena().before(fork_mark_, f)) bodies_done_.push_back(f);
''')
sub('support/common.h','''    void release_before(usize mark) {
''','''    bool before(usize mark, const void* p) const {
        auto at = reinterpret_cast<usize>(p);
        if (mark != sorted_for_) {
            sorted_for_ = mark;
            sorted_.assign(chunks_.begin(), chunks_.begin() + mark);
            std::sort(sorted_.begin(), sorted_.end());
        }
        usize lo = 0, hi = sorted_.size();
        while (lo < hi)
            if (usize mid = (lo + hi) / 2; sorted_[mid].first <= at) lo = mid + 1;
            else hi = mid;
        return lo && at < sorted_[lo - 1].first + sorted_[lo - 1].second;
    }
    void release_before(usize mark) {
''')
sub('support/common.h','''    Vec<Pair<usize, usize>> chunks_;
};''','''    Vec<Pair<usize, usize>> chunks_;
    mutable Vec<Pair<usize, usize>> sorted_;
    mutable usize sorted_for_ = 0;
};''')
M='driver/main.cpp'
s=open(M).read()
# order: C++ files that stay, tail, C files
s=s.replace('''            // Compile server: C files, C++ files, C files named in FTLC_C_LATE=<part of a path>[:...], then the tail in the
            // order of FTLC_TAIL. FTLC_C_LAST=1: all C files after the tail, as in a build without a server.
''','''            // Compile server: C++ files, the tail in the order of FTLC_TAIL, C files. The server itself swaps the last two.
''')
a=s.index('            static const bool c_last = std::getenv("FTLC_C_LAST")'); b=s.index('            Vec<Pair<Pair<int, usize>, usize>> at;'); s=s[:a]+s[b:]
s=s.replace("int group = in_tail(u) ? 3 : u.cxx ? 1 : c_last ? 4 : is_late(u) ? 2 : 0;\n                at.push_back({{group, group == 3 ? ","int group = in_tail(u) ? 1 : u.cxx ? 0 : 2;\n                at.push_back({{group, group == 1 ? ")
s=s.replace("return p.first.first < 3; }));","return p.first.first < 1; }));\n            tail.n_tail = usize(count_if(at, [](const auto& p) { return p.first.first == 1; }));")
s=s.replace('''    for (usize k = 0; k < n_units; ++k) {
        us[k].root = u32(targets.size() + k);''','''    for (usize k = n_units; k < units.size(); ++k)
        if (String target = isa_predefs(pragma_target_isa(units[k].src, units[k].isa, units[k].scan.pragmas)); !contains(targets, target))
            targets.push_back(std::move(target));
    for (usize k = 0; k < n_units; ++k) {
        us[k].root = u32(targets.size() + k);''')
a=s.index('struct Tail {'); b=s.index('struct ProviderPass {')
s=s[:a]+open('<qt>/scratch/report/warm/scripts/tail.inc').read()+'\n'+s[b:]
s=s.replace('''        parse_setup.more = [](void* t, Vec<Token>& toks) { return static_cast<Tail*>(t)->more(toks); };
        parse_setup.more_arg = &tail, parse_setup.more_room = usize{1} << 22;
''','''        tail.unit_langs = &unit_langs, tail.unit_common = &unit_common, tail.unit_contracts = &unit_contracts;
        parse_setup.more = [](void* t, Vec<Token>& toks) { return static_cast<Tail*>(t)->more(toks); };
        parse_setup.scout = [](void* t, Vec<void*>& needed) { return static_cast<Tail*>(t)->scout(needed); };
        parse_setup.serve = [](void* t, void (*learn)(void*, const Vec<void*>&), void* p) { static_cast<Tail*>(t)->serve(learn, p); };
        parse_setup.at_tail = [](void* t) { return static_cast<Tail*>(t)->at_tail(); };
        parse_setup.report = [](void* t, const Vec<void*>& needed) { static_cast<Tail*>(t)->report(needed); };
        parse_setup.more_arg = &tail;
        usize later_text = look.text.size();
        parse_setup.more_room = (usize{1} << 22) + (tail.token_room = later_text / 2);
        Ftl::stamp("server: later files looked at");
''')
open(M,'w').write(s)
