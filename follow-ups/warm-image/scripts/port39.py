exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('ir/kept.h','''        bool settled = false;  // its exception flags are final
''','''        bool settled = false;  // its exception flags are final
        u8 suspends = 0;       // part of a coroutine that is split with others of its module? 0: not looked at, 1: no, 2: yes
''')
sub('front/parser_impl.h','''    void note_caught();
''','''    void note_caught();
    void note_coroutines();
''')
f='front/sema_exceptions.cpp'
sub(f,'''void Parser::spread_exceptions(''','''// A coroutine is cut at its suspend points after everything between them and it has been inlined, and its frame size is a function
// of its own: these stay together in the program's own code.
void Parser::note_coroutines() {
    if (!has_coro_) return;
    auto named = [](const Func* f, StringView what) { return interner().name(f->name).starts_with(what); };
    auto tree = [](Func* f) -> Kept::Tree* { return f->kept_at ? &kept.trees[f->kept_at - 1] : nullptr; };
    for (bool more = true, first = true; more; first = false) {
        more = false;
        if (!first)  // their callers may have been looked at before them
            for (Kept::Tree& t : kept.trees) t.suspends = t.suspends == 1 ? 0 : t.suspends;
        for (Func* f : prog_.funcs) {
            Kept::Tree* t = tree(f);
            if (!t || t->suspends) continue;
            t->suspends = 1;
            if (t->open) continue;  // a dispatcher calls whatever there is
            if (named(f, "__ftl_co_")) {
                t->suspends = 2;
                continue;
            }
            Vec<Func*> calls;
            collect_calls(f->body, calls, ThrowFilter{});
            for (Func* c : calls) {
                while (c->link) c = c->link;
                const Kept::Tree* u = tree(c);
                if (named(c, "__ftl_co_suspend_") || named(c, "__ftl_co_wait") || named(c, "__ftl_co_initial") || (u && u->suspends == 2 && !named(c, "__ftl_co_"))) {
                    t->suspends = 2, more = true;
                    if (std::getenv("FTLC_KEEP_LOG")) std::fprintf(stderr, "SUSPENDS %s calls %s\n", String(interner().name(f->name)).c_str(), String(interner().name(c->name)).c_str());
                    break;
                }
            }
        }
    }
    usize n = 0;
    for (Func* f : prog_.funcs)
        if (Kept::Tree* t = tree(f); t && t->suspends == 2) t->open = 2, ++n;
    std::fprintf(stderr, "SERVER: %zu functions belong to coroutines\\n", n);
}

void Parser::spread_exceptions(''')
sub('front/parser.cpp','''    settle_exceptions();
    if (out)''','''    note_coroutines();
    settle_exceptions();
    if (out)''')
