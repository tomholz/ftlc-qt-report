exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser_impl.h'
sub(f,'''    void finish_exceptions();
''','''    void finish_exceptions();
    void spread_exceptions(const struct ThrowFilter& tf, Vec<Expr*>& rewritten, bool settle);
    void settle_exceptions();
''')
f='front/sema_exceptions.cpp'
sub(f,'''        tf = {throw_point_, prog_.uncaught, &catchable, &rewritten};
    }
    if (has_coro_) {
''','''        tf = {throw_point_, prog_.uncaught, &catchable, &rewritten};
    }
    spread_exceptions(tf, rewritten, false);
}

// Compile server, before the first copy and after bodies were added: the exception flags of the functions that are whole are the
// same in every program, because an open function counts as one that throws. The copies need not read their trees again.
void Parser::settle_exceptions() {
    if (!exc_active_) return;
    for (auto [f, throws, checks] : kept.flags) f->may_throw = throws, f->exc_checks = checks;
    kept.flags.clear();
    for (Func* f : prog_.funcs) {
        kept.flags.push_back({f, f->may_throw, f->exc_checks});
        if (f->strict_noexcept || f->link || f == exc_isa_ || f == exc_end_ || f == exc_free_) continue;
        if (!f->runtime || f->dispatcher || f->dispatch_of() || f == callable_mgr_ || f == tls_lazy_)
            if (kept.open(f)) f->may_throw = true;
    }
    Vec<Expr*> none;
    spread_exceptions({}, none, true);
    for (auto& [f, t] : kept.trees) t.settled = kept.whole(f);
}

void Parser::spread_exceptions(const ThrowFilter& tf, Vec<Expr*>& rewritten, bool settle) {
    if (has_coro_) {
''')
sub(f,'''    for (Func* f : prog_.funcs)
        if (f->body && !f->may_throw) {
            graph.push_back''','''    usize changed = 0;
    for (Func* f : prog_.funcs)
        if (f->body && (kept.verify || !f->may_throw)) {
            if (kept.on && !settle)
                if (const Kept::Tree* t = kept.tree(f); t && t->settled) {
                    changed += !kept.whole(f);
                    if (!kept.verify) continue;
                }
            if (f->may_throw) continue;
            graph.push_back''')
sub(f,'''            f->exc_checks |= t->exc_checks;
        }
''','''            f->exc_checks |= t->exc_checks;
        }
    if (changed) std::fprintf(stderr, "SERVER: %zu functions changed after the copy was made\\n", changed);
    if (kept.verify && !settle)
        for (auto [f, throws, checks] : before)
            if (f->may_throw != throws || f->exc_checks != checks)
                std::fprintf(stderr, "DIFFER flags %d%d now %d%d %s\\n", throws, checks, f->may_throw, f->exc_checks,
                             String(interner().name(f->name)).c_str());
''')
sub(f,'''    usize changed = 0;
''','''    usize changed = 0;
    Vec<std::tuple<Func*, bool, bool>> before;
    if (kept.verify && !settle)
        for (Func* f : prog_.funcs)
            if (const Kept::Tree* t = kept.tree(f); t && t->settled) before.push_back({f, f->may_throw, f->exc_checks});
''')
f='ir/kept.h'
sub(f,'''        u8 open;  // 1: others call it through a stub; 2: it is also never kept
''','''        u8 open;  // 1: others call it through a stub; 2: it is also never kept
        bool settled = false;  // its exception flags are final
''')
sub(f,'''    UnorderedMap<const Func*, Tree> trees;
''','''    UnorderedMap<const Func*, Tree> trees;
    Vec<std::tuple<Func*, bool, bool>> flags;  // the exception flags as the analysis of the bodies left them
''')
f='front/parser.cpp'
sub(f,'''    if (out) std::fprintf(stderr, "SERVER: kept code of''','''    settle_exceptions();
    if (out) std::fprintf(stderr, "SERVER: kept code of''')
