exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='ir/kept.h'
sub(f,'''    UnorderedMap<const Func*, Tree> trees;
''','''    // A copy that only makes code to keep, for the functions `part` of `parts` (0: none of this; the parts save memory).
    usize part = 0, parts = 0;
    bool learning = false, filling = false;
    UnorderedMap<const Func*, usize> part_of;
    bool in_part(const Func* f) const {
        auto it = part_of.find(f);
        return it != part_of.end() && it->second == part;
    }
    UnorderedMap<const Func*, Tree> trees;
''')
f='ir/lower.cpp'
sub(f,'''        KeptCode k(kept.find(f));
''','''        if (kept.parts) return;
        KeptCode k(kept.find(f));
''')
sub(f,'''            if (f->body && !kept.find(f).empty()) irf->held = irf->undefined = true;
''','''            if (f->body && (kept.parts ? !kept.in_part(f) : !kept.find(f).empty())) irf->held = irf->undefined = true;
            irf->anchored = kept.parts != 0;
''')
sub(f,'''copy = !stub && g->held && kept.find(f).size() <= kept.inline_limit;''','''copy = !stub && g->held && (kept.parts ? small(f) : kept.find(f).size() <= kept.inline_limit);''')
sub(f,'''    // What the function being lowered may know''','''    static bool count(const Stmt* s, int& left) {
        if (!s) return true;
        if (--left < 0) return false;
        for (const Expr* e : {s->expr, s->step_expr()})
            if (!count(e, left)) return false;
        for (const Stmt* c : {s->init, s->body, s->else_stmt()})
            if (!count(c, left)) return false;
        for (const Stmt* c : s->clist())
            if (!count(c, left)) return false;
        return true;
    }
    static bool count(const Expr* e, int& left) {
        if (!e) return true;
        if (--left < 0) return false;
        for (const Expr* c : {e->a, e->b, e->third()})
            if (!count(c, left)) return false;
        for (const Expr* c : e->cargs())
            if (!count(c, left)) return false;
        return count(e->body_stmt(), left);
    }
    static bool small(const Func* f) {
        int left = f->always_inline ? 1000 : 100;
        return count(f->body, left);
    }
    // What the function being lowered may know''')
sub(f,'''            if (prog.main) l.func_of(prog.main);
            for (Func* r : prog.roots) l.func_of(r);
''','''            if (kept.parts) {
                Vec<Func*> all;
                for (Func* f : prog.funcs)
                    if (f->body && !f->link && kept.whole(f)) all.push_back(f);
                for (usize k = 0; k < all.size(); ++k) kept.part_of[all[k]] = k * kept.parts / all.size() + 1;
                for (Func* f : all)
                    if (kept.in_part(f)) l.func_of(f);
            } else {
                if (prog.main) l.func_of(prog.main);
                for (Func* r : prog.roots) l.func_of(r);
            }
''')
sub(f,'''        mod.main = prog.main ?''','''        mod.main = prog.main && !kept.parts ?''')
f='arch/x64/codegen.cpp'
sub(f,'''    UnorderedSet<const Function*> reached;
    Vec<Function*> work;
    auto visit = [&](Function* f) {
        while (f->alias)''','''    if (kept.parts) return;
    UnorderedSet<const Function*> reached;
    Vec<Function*> work;
    auto visit = [&](Function* f) {
        while (f->alias)''')
f='driver/main.cpp'
sub(f,'''        needed.resize(num());
        for (void*& p : needed) p = reinterpret_cast<void*>(num());
''','''        for (u64 n = num(); n; --n) needed.push_back(reinterpret_cast<void*>(num()));
''')
sub(f,'''    void wait_for(int pid) {''','''    // In a copy that has analysed the whole program: further copies of it make the code to keep, part after part.
    static void fill() {
        using Ftl::kept;
        const char* n = std::getenv("FTLC_KEEP_PARTS");
        usize parts = n ? usize(std::atoi(n)) : kept.trees.size() / 40000 + 1;
        int own = exchange(report_to, -1);
        Vec<String> got;
        for (usize k = 1; k <= parts; ++k) {
            int ends[2];
            if (pipe(ends) != 0) Ftl::fatal("FTLC_SERVE: no pipe");
            int pid = Ftl::fork_compiler();
            close(ends[pid ? 1 : 0]);
            if (!pid) {
                report_to = ends[1], kept.part = k, kept.parts = parts, kept.needed.clear();
                return;
            }
            Vec<void*> none;
            usize before = kept.store.size();
            receive(ends[0], none);
            if (kept.store.size() > before) got.push_back(kept.store.back().substr(8));
            int status = 0;
            waitpid(pid, &status, 0);
            std::fprintf(stderr, "SERVER: part %zu of %zu done at %.3f s, status %d\\n", k, parts, Ftl::since_fork(), status);
            if (status) _exit(1);
        }
        kept.fresh = std::move(got);
        report_to = own;
    }

    void wait_for(int pid) {''')
sub(f,'''        std::fprintf(stderr, "SERVER 0: ready\\n");
''','''        if (const char* k = std::getenv("FTLC_KEEP"); k && *k != '0') {
            // What builds of these files need: first the trees they use (copies that stop there), then all code.
            auto start = std::chrono::steady_clock::now();
            auto say = [&](const char* what, usize n) {
                std::fprintf(stderr, "SERVER: %s (%zu) %.2f s\\n", what, n,
                             std::chrono::duration<f64>(std::chrono::steady_clock::now() - start).count());
            };
            usize last = 0;
            for (int round = 0; round < 5; ++round) {
                int from = -1, pid = fork_reporting(from);
                if (pid == 0) return void(serving = Ftl::kept.on = Ftl::kept.learning = true);
                Vec<void*> needed;
                receive(from, needed);
                wait_for(pid);
                say("bodies the changing files need", needed.size());
                if (needed.empty() || needed.size() == last) break;
                last = needed.size();
                learn(parser, needed);
            }
            int from = -1, pid = fork_reporting(from);
            if (pid == 0) return void(serving = Ftl::kept.on = Ftl::kept.filling = true);
            Vec<void*> needed;
            receive(from, needed);
            wait_for(pid);
            say("functions compiled ahead", Ftl::kept.code.size());
        }
        std::fprintf(stderr, "SERVER 0: ready\\n");
''')
sub(f,'''    usize front_end = arena().mark();
''','''    if (Ftl::kept.learning) Tail::report(), _exit(0);
    if (Ftl::kept.filling) {
        Tail::fill();
        if (!Ftl::kept.parts) Tail::report(), _exit(0);
    }
    usize front_end = arena().mark();
''')
sub(f,'''    mem("optimized");
''','''    mem("optimized");
    if (Ftl::kept.parts) Tail::report(), _exit(0);
''')
