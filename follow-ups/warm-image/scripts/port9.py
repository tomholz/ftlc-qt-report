exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/parser_impl.h','''    void reopen_group();
''','''    void reopen_group();
    Vec<Pair<Func*, Type*>> cxx_types_;  // compile server: C functions with the types the C++ files gave them
''')
F='front/parser.cpp'
sub(F,'''            settle_bodies();
            group_views_.push_back({}), leave_unit_tables(group_views_.back(), true);
''','''            settle_bodies();
            if (parse_setup.serve)
                for (Func* f : prog_.funcs)
                    if (!f->runtime && !f->body && !f->cls && f->ty) cxx_types_.push_back({f, f->ty});
            group_views_.push_back({}), leave_unit_tables(group_views_.back(), true);
''')
sub(F,'''    open_view(v);
    // The template instances''','''    open_view(v);
    // A definition in a C file has replaced the type, and C types do not say which pointers are to const.
    for (auto [f, t] : exchange(cxx_types_, {}))
        if (f->ty != t && f->ty->params.size() == t->params.size() && f->ty->variadic == t->variadic) f->ty = t;
    // The template instances''')
