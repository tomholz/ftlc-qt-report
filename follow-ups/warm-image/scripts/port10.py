exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/parser_impl.h','''    Vec<Pair<Func*, Type*>> cxx_types_;  // compile server: C functions with the types the C++ files gave them
''','''    Vec<Pair<u32, Func*>> cxx_c_funcs_;  // compile server: C functions as the C++ files declare them
''')
F='front/parser.cpp'
sub(F,'''                for (Func* f : prog_.funcs)
                    if (!f->runtime && !f->body && !f->cls && f->ty) cxx_types_.push_back({f, f->ty});
''','''                for (Func* f : prog_.funcs)
                    if (f->c_linkage == 2 && !f->runtime && !f->ns && f->name < table_.size())
                        for (const Entry& e : table_[f->name])
                            if (e.depth == 0 && e.kind == EntryKind::Func && e.p == f) cxx_c_funcs_.push_back({f->name, f});
''')
sub(F,'''    // A definition in a C file has replaced the type, and C types do not say which pointers are to const.
    for (auto [f, t] : exchange(cxx_types_, {}))
        if (f->ty != t && f->ty->params.size() == t->params.size() && f->ty->variadic == t->variadic) f->ty = t;
''','''    // A C file's declaration has taken the place of the C++ one, and C types do not say which pointers are to const.
    for (auto [sym, f] : exchange(cxx_c_funcs_, {}))
        for (Entry& e : table_[sym])
            if (e.depth == 0 && e.kind == EntryKind::Func && e.p != f && static_cast<Func*>(e.p)->c_linkage == 1) {
                e.p = f, chain_cut(sym);
                break;
            }
    forget_all_lookups();
''')
