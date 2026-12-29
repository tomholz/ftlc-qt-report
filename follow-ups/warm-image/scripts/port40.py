exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser.cpp'
sub(f,'''    for (LexResult::AttrRec& r : lx_.attrs) r.at += u32(pos_);
''','''    // `operator co_await` is one name, as for the first files
    Vec<usize> drop;
    for (usize i = 1; i < t.size(); ++i)
        if (t[i].kind == Tok::Ident && t[i].sym == sym_co_await_ && sym_co_await_ && t[i - 1].kind == Tok::Ident && t[i - 1].sym == S_operator)
            t[i - 1].sym = interner().intern("__ftl_op_co_await"), has_op_co_await_ = true, drop.push_back(i);
    if (!drop.empty()) {
        auto moved = [&](auto& r) { r.at -= u32(std::ranges::lower_bound(drop, usize(r.at)) - drop.begin()); };
        for (LexResult::AttrRec& r : lx_.attrs) moved(r);
        for (LexResult::HostAttr& h : lx_.host_attrs) moved(h);
        usize to = drop[0], k = 0;
        for (usize i = to; i < t.size(); ++i)
            if (k < drop.size() && drop[k] == i) ++k;
            else t[to++] = t[i];
        t.resize(to);
    }
    for (LexResult::AttrRec& r : lx_.attrs) r.at += u32(pos_);
''')
