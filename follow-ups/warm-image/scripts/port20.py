exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('ir/lower.h','''[[nodiscard]] Module lower(''','''void divide_kept(Program& prog, usize each);  // compile server: the functions the program uses, in parts of about `each`
[[nodiscard]] Module lower(''')
f='ir/lower.cpp'
sub(f,'''Module lower(Program& prog, const LowerOptions& opts) { return''','''void divide_kept(Program& prog, usize each) {
    LowerTrees walk;
    UnorderedSet<const Func*> seen;
    Vec<Func*> work, whole;
    auto visit = [&](Func* f) {
        while (f->link) f = f->link;
        if (f->body && seen.insert(f).second) work.push_back(f);
    };
    for (Func* f : {prog.main, prog.uncaught, prog.alloca_mark, prog.alloca_release, prog.memset, prog.ubsan})
        if (f) visit(f);
    for (Func* f : prog.roots) visit(f);
    for (auto& [at, refs] : prog.asm_refs)
        for (const Program::AsmRef& r : refs)
            if (r.fn) visit(r.fn);
    while (!work.empty()) {
        Func* f = work.back();
        work.pop_back();
        walk.calls.clear(), walk.stmt(f->body);
        for (auto [id, g] : f->rare.get().fp_table) visit(g);
        for (Func* g : walk.calls) visit(g);
    }
    for (Func* f : prog.funcs)
        if (seen.contains(f) && kept.whole(f)) whole.push_back(f);
    kept.parts = whole.size() / each + 1;
    for (usize k = 0; k < whole.size(); ++k) kept.part_of[whole[k]] = k * kept.parts / whole.size() + 1;
}

Module lower(Program& prog, const LowerOptions& opts) { return''')
sub(f,'''                Vec<Func*> all;
                for (Func* f : prog.funcs)
                    if (f->body && !f->link && kept.whole(f)) all.push_back(f);
                for (usize k = 0; k < all.size(); ++k) kept.part_of[all[k]] = k * kept.parts / all.size() + 1;
                for (Func* f : all)
                    if (kept.in_part(f)) l.func_of(f);
''','''                for (Func* f : prog.funcs)
                    if (kept.in_part(f)) l.func_of(f);
''')
f='driver/main.cpp'
sub(f,'static void fill() {','static void fill(Ftl::Program& prog) {')
sub(f,'''        usize parts = n ? usize(std::atoi(n)) : kept.trees.size() / 40000 + 1;
''','''        Ftl::IR::divide_kept(prog, n ? usize(std::atoi(n)) : 50000);
        usize parts = exchange(kept.parts, 0);
        std::fprintf(stderr, "SERVER: %zu functions to compile ahead, found at %.3f s\\n", kept.part_of.size(), Ftl::since_fork());
''')
sub(f,'Tail::fill();','Tail::fill(prog);')
sub(f,'FTLC_KEEP_PARTS','FTLC_KEEP_PART')
