exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser_impl.h'
sub(f,'''    Func* fp_wide_[2] = {nullptr, nullptr};
''','''    Func* fp_wide_[2] = {nullptr, nullptr};
    // Compile server: the cases known before the fork, a function with kept code; a copy adds the cases of its own files before it.
    Func* fp_wide_base_[2] = {nullptr, nullptr};
''')
sub(f,'''        Stmt *cs = nullptr, *ret = nullptr;
    };
    UnorderedMap<Func*, FpWideArm>''','''        Stmt *cs = nullptr, *ret = nullptr;
        bool own = false;  // not in fp_wide_base_
    };
    UnorderedMap<Func*, FpWideArm>''')
sub(f,'''    Func* global_init_func();
''','''    Func* global_init_func();
    void split_global_init();
''')
f='front/sema_funcptr.cpp'
sub(f,'''        if (!w) continue;
        Override in_w(fn_, w);
        Stmt*& sw = fp_wide_sw_[sse];
        if (!sw) {
''','''        if (!w) continue;
        Func* const outside = w;
        Func*& base = fp_wide_base_[sse];
        const bool make_base = kept.general && !kept.on, delta = kept.on && base;
        if (make_base && !base) {
            Vec<Type*> ps(w->ty->params.begin(), w->ty->params.end());
            base = internal_func(interner().intern(String(interner().name(w->name)) + "_base"), w->ty->base, ps);
        }
        if (make_base) w = base;
        Override in_w(fn_, w);
        Stmt*& sw = fp_wide_sw_[sse];
        if (delta && !fp_wide_own_[sse]) fp_wide_own_[sse] = true, sw = nullptr;
        if (!sw) {
''')
sub(f,'''                && arm.cxx == cxx()) {
                sw->list''' if False else '''            if (arm.cs && arm.ty == f->ty && arm.body == (f->body != nullptr) && arm.cxx == cxx()) {
''','''            if (arm.cs && arm.ty == f->ty && arm.body == (f->body != nullptr) && arm.cxx == cxx()) {
                if (delta && !arm.own) continue;
''')
sub(f,'fp_wide_arms_[sse][f] = {f->ty, f->body != nullptr, cxx(), cs, ret};','fp_wide_arms_[sse][f] = {f->ty, f->body != nullptr, cxx(), cs, ret, delta};')
sub(f,'''        Stmt* outer = block_of({sw}, loc);
        outer->list().push_back(return_of(cast(int_lit(0, int_type, loc), w->ty->base), loc));
        w->body = outer;
''','''        auto to_base = [&] {
            fn_ = outside;
            Vec<Expr*> a;
            for (Var* p : outside->params) a.push_back(var_ref(p, loc));
            return return_of(call_func(base, a, loc), loc);
        };
        Stmt* outer = block_of({sw}, loc);
        outer->list().push_back(delta ? to_base() : return_of(cast(int_lit(0, int_type, loc), w->ty->base), loc));
        w->body = outer;
        if (make_base) outside->body = block_of({to_base()}, loc);
''')
sub('front/parser_impl.h','''    Stmt* fp_wide_sw_[2] = {};
''','''    Stmt* fp_wide_sw_[2] = {};
    bool fp_wide_own_[2] = {};
''')
f='front/parse_decls.cpp'
sub(f,'''void Parser::static_member_definition(''','''// Compile server, before the fork: the start-up code so far goes into a function of its own, whose code can be kept.
void Parser::split_global_init() {
    if (!kept.general || !global_init_ || global_init_->body->list().size() < 2) return;
    Vec<Stmt*>& list = global_init_->body->list();
    if (!init_prio_code_.empty()) {
        std::ranges::stable_sort(init_prio_code_, {}, &PrioCode::prio);
        Vec<Stmt*> order;
        Vec<bool> moved(list.size());
        for (const PrioCode& pc : init_prio_code_)
            for (usize k = pc.begin; k < pc.end; ++k) order.push_back(list[k]), moved[k] = true;
        for (usize k = 0; k < list.size(); ++k)
            if (!moved[k]) order.push_back(list[k]);
        list = std::move(order), init_prio_code_.clear();
    }
    usize unused = 0;
    for (const LazyStatic& ls : lazy_statics_)
        if (ls.fn == global_init_) unused += !ls.var->referenced, ls.var->referenced = true;
    std::erase_if(lazy_statics_, [&](const LazyStatic& ls) { return ls.fn == global_init_; });
    Func* g = arena().make<Func>();
    *g = *global_init_;
    g->name = interner().intern("__ftl_global_init_base");
    prog_.funcs.push_back(g);
    std::fprintf(stderr, "SERVER: start-up code of %zu statements, %zu of them for variables without a use so far\\n", list.size(), unused);
    global_init_->body = mk_stmt(StmtKind::Block, {});
    global_init_->locals.clear();
    Override in_init(fn_, global_init_);
    global_init_->body->list().push_back(expr_stmt(call_func(g, {}, SrcLoc{}), SrcLoc{}));
}

void Parser::static_member_definition(''')
f='front/parser.cpp'
sub(f,'''    p->fork_mark_ = arena().mark();
    p->note_trees();
''','''    p->split_global_init();
    p->fork_mark_ = arena().mark();
    p->note_trees();
''')
sub(f,'''        stamp("server: ready");
        fork_mark_''','''        split_global_init();
        stamp("server: ready");
        fork_mark_''')
