exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='ir/ir.h'
sub(f,'''    void* code = nullptr;
    void* memo = nullptr;
''','''    void* code = nullptr;
    void* memo = nullptr;
    // Compile server (kept.h): `alias` is the function a call really reaches, `src` the front end's function.
    Function* alias = nullptr;
    const void* src = nullptr;
    bool held = false, anchored = false, keepable = false;
''')
sub(f,'''    Vec<Function*> funcs;
    Unique<''','''    Vec<Function*> funcs;
    Vec<Function*> layout;
    Unique<''')
f='ir/lower.cpp'
sub(f,'#include "ir/alias.h"\n','#include "ir/alias.h"\n#include "ir/kept.h"\n')
sub(f,'''        LoweredRefs* refs;
    };
    Vec<NodeInfo> node{};''','''        LoweredRefs* refs;
        u32 stub = 0, copy = 0;  // other nodes that stand for this function
    };
    struct Work {
        Func* f;
        Function* irf;
        LoweredRefs* refs;
    };
    Vec<Work> work{};
    Vec<NodeInfo> node{};''')
sub(f,'''        LowerTrees trees;
        if (mem_lower) trees.plan(sh, prog);
        if (mem_lower) {''','''        const bool drop_trees = mem_lower && !kept.on;
        if (kept.on) {
            kept.globals = prog.globals;
            for (usize done = 0; done < sh.work.size();) {
                Vec<LowerShared::Work> wave(sh.work.begin() + done, sh.work.end());
                done = sh.work.size();
                parallel_for(iota_order(wave.size()), wave.size() * 200 * work_ns, [&](u32 k) {
                    Lowerer l(sh, *wave[k].refs);
                    if (wave[k].irf->held) l.take_kept(wave[k].f, wave[k].irf);
                    else l.lower_func(wave[k].f, wave[k].irf);
                });
            }
        }
        LowerTrees trees;
        if (drop_trees) trees.plan(sh, prog);
        if (drop_trees) {''')
sub(f,'''        for (usize done = mem_lower ? trees.planned : 0; done''','''        for (usize done = drop_trees ? trees.planned : 0; done''')
sub(f,'''                mod.funcs.push_back(sh.node[nd].irf);
                work.push_back(nd);''','''                Function* irf = sh.node[nd].irf;
                if (kept.on && !(irf->alias && irf->blocks.empty())) {
                    if (!irf->alias) mod.layout.push_back(irf);
                    if (!irf->held) mod.funcs.push_back(irf);
                } else if (!kept.on) mod.funcs.push_back(irf);
                work.push_back(nd);''')
sub(f,'''    Function* func_of(Func* f) {
        while (f->link) f = f->link;
''','''    bool whole_ = false;  // the function being lowered is the same in every build of this server

    // Its code from an earlier build.
    void take_kept(Func* f, Function* irf) {
        KeptCode k(kept.find(f));
        Vec<Function*> to;
        for (Func* c : k.callees) {
            Function* t = main_node(c);
            std::atomic_ref<bool>(t->anchored).store(true, std::memory_order_relaxed);
            to.push_back(t);
        }
        for (i32 s : k.strings) refs_.strings.push_back(s);
        if (!f->rare.get().fp_table.empty()) {
            i64 top = 0;
            for (auto [id, t] : f->rare.get().fp_table) top = max(top, id);
            irf->fnptr_table.assign(usize(top) + 1, main_node(f->rare.get().fp_table[0].second));
            for (auto [id, t] : f->rare.get().fp_table) irf->fnptr_table[id] = main_node(t);
            for (Function* t : irf->fnptr_table) std::atomic_ref<bool>(t->anchored).store(true, std::memory_order_relaxed);
        }
        irf->code = Backend::decode_kept(*irf, k, to);
        kept.reused.fetch_add(1, std::memory_order_relaxed);
    }
    Function* serve_ir_function(Func* f) {
        Function* irf = make_ir_function(f);
        irf->src = f;
        if (irf->attrs & (FnAttr::Pure | FnAttr::Const)) irf->reg_ret = false;
        return irf;
    }
    Function* main_node(Func* f, u32* at = nullptr) {
        while (f->link) f = f->link;
        std::atomic_ref<void*> slot(f->lower_node);
        auto* n = static_cast<const LowerShared::Node*>(slot.load(std::memory_order_acquire));
        if (!n) {
            Function* irf = serve_ir_function(f);
            if (f->body && !kept.find(f).empty()) irf->held = irf->undefined = true;
            std::unique_lock<Mutex> lock(sh_.mu);
            n = static_cast<const LowerShared::Node*>(slot.load(std::memory_order_relaxed));
            if (!n) {
                u32 index = u32(sh_.node.size());
                LoweredRefs* r = &sh_.ref_store.emplace_back();
                sh_.node.push_back({f, irf, r});
                if (f->body) sh_.work.push_back({f, irf, r});
                n = arena().make<LowerShared::Node>(LowerShared::Node{irf, index});
                slot.store(const_cast<LowerShared::Node*>(n), std::memory_order_release);
            }
        }
        refs_.nodes.push_back(n->index);
        if (at) *at = n->index;
        return n->irf;
    }
    // What the function being lowered may know of `f`: a stub nothing, a copy the body of a function whose code is kept.
    Function* served(Func* f) {
        while (f->link) f = f->link;
        u32 at = 0;
        Function* g = main_node(f, &at);
        if (!src_ || !f->body) return g;
        bool stub = whole_ && kept.open(f), copy = !stub && g->held && kept.find(f).size() <= kept.inline_limit;
        if (!stub && !copy) return g;
        Function* s = nullptr;
        for (bool made = false;; made = true) {
            Guard lock(sh_.mu);
            u32& slot = stub ? sh_.node[at].stub : sh_.node[at].copy;
            if (!slot && made) {
                slot = u32(sh_.node.size());
                LoweredRefs* r = &sh_.ref_store.emplace_back();
                r->nodes.push_back(at);
                u32 index = slot;
                sh_.node.push_back({f, s, r});
                if (copy) sh_.work.push_back({f, s, r});
                return refs_.nodes.push_back(index), s;
            }
            if (slot) return refs_.nodes.push_back(slot), sh_.node[slot].irf;
            s = serve_ir_function(f);
            s->alias = g;
            if (stub) s->undefined = true, s->dispatch_arg = -1, s->dispatch_targets = 0, s->fnptr_thunk = s->always_inline = false;
        }
    }
    Function* func_of(Func* f) {
        if (kept.on) [[unlikely]] return served(f);
        while (f->link) f = f->link;
''')
sub(f,'''        src_ = src;
        ub_ = prog_.ubsan''','''        src_ = src;
        if (kept.on) whole_ = kept.whole(src), f->keepable = whole_ && !f->alias;
        ub_ = prog_.ubsan''')
f='ir/pipeline.cpp'
sub(f,'#include "ir/facts.h"\n','#include "ir/facts.h"\n#include "ir/kept.h"\n')
sub(f,'namespace Ftl::IR {\n\nu64 function_size','namespace Ftl {\nKept kept;\n}\n\nnamespace Ftl::IR {\n\nu64 function_size')
sub(f,'''    if (level >= 2) propagate_constant_arguments(m);
    pass_in_registers(m);
''','''    if (kept.on) {
        // The copies have been inlined where they fit; the other calls reach the kept code.
        for (Function* f : m.funcs) {
            check_calls(*f);
            for (Inst* i : f->calls)
                if (Function* g = i->callee; g && g->alias && g->alias->held) i->callee = g->alias;
        }
        std::erase_if(m.funcs, [](const Function* f) { return f->alias != nullptr; });
        m.function_sizes = {};
    }
    if (level >= 2 && !kept.on) propagate_constant_arguments(m);
    if (!kept.on) pass_in_registers(m);
''')
sub(f,'''    stamp("  opt: functions done");
''','''    stamp("  opt: functions done");
    if (kept.on && sink) sink->join_kept(m);
''')
sub('ir/passes.h','''    virtual bool same_code(''','''    virtual void join_kept(Module&) {}
    virtual bool same_code(''')
f='ir/constants.cpp'
sub(f,'''    m.address_taken_globals = std::move(taken);
''','''    if (kept.on)  // a later build of this server may write any of them
        for (usize g = 0; g < n; ++g) written[g] = !m.globals[g].readonly, taken[g] = 1;
    m.address_taken_globals = std::move(taken);
''')
s=open(f).read(); i=s.index('#include "ir/'); s=s[:i]+'#include "ir/kept.h"\n'+s[i:]; open(f,'w').write(s)
f='ir/inline.cpp'
sub(f,'#include "ir/facts.h"\n','#include "ir/facts.h"\n#include "ir/kept.h"\n')
sub(f,'''        f->reachable = f == m.main ||''','''        f->reachable = f->anchored || f == m.main ||''')
sub(f,'''        g->reachable = true;
        work.push_back(g);''','''        g->reachable = true;
        if (g->alias && !g->alias->reachable) g->alias->reachable = true, work.push_back(g->alias);
        work.push_back(g);''')
sub('backend/backend.h','''    bool same_code(''','''    void join_kept(IR::Module& m) override;
    bool same_code(''')
f='arch/x64/codegen.cpp'
sub(f,'#include "ir/cfg.h"\n','#include "ir/cfg.h"\n#include "ir/kept.h"\n')
sub(f,'''void Executable::take(IR::Function& f) {
''','''}

namespace Ftl::Backend {
void* decode_kept(IR::Function& f, const KeptCode& k, const Vec<IR::Function*>& callees) {
    CodeRefs refs;
    refs.callees.list = callees, refs.strings.list = k.strings;
    for (const Var* v : k.globals) {
        if (v->id < 0 || usize(v->id) >= kept.globals.size() || kept.globals[v->id] != v)
            fatal("restart the compile server: '{}' is no longer a variable of the program", interner().name(v->name));
        refs.globals.list.push_back(v->id);
    }
    auto* out = new FuncCode;
    if (!decode_code(decode_consts(k.rest, f.local_consts), refs, *out)) fatal("internal: kept code of '{}'", f.name);
    out->code_hash = std::hash<StringView>{}({reinterpret_cast<const char*>(out->a.code.data()), out->a.code.size()});
    return out;
}

static String encode_kept(const Function& f, const FuncCode& fc) {
    if (!f.keepable || !fc.asm_calls.empty() || f.asm_impossible_at) return {};
    CodeRefs refs;
    for (const SymReloc& r : fc.abs) {
        if (r.image) return {};
        if (r.pool || r.local || r.code) continue;
        if (r.is_string ? usize(r.index) >= kept.strings
                        : usize(r.index) >= kept.globals.size() || !arena().before(kept.mark, kept.globals[r.index]))
            return {};
        (r.is_string ? refs.strings : refs.globals).ordinal(r.index);
    }
    for (const CallFix& c : fc.calls) {
        if (!c.target->src || !arena().before(kept.mark, c.target->src)) return {};
        refs.callees.ordinal(c.target);
    }
    String code = encode_code(fc, refs), out;
    if (code.empty()) return {};
    auto raw = [&](const void* p, usize n) { out.append(static_cast<const char*>(p), n); };
    for (usize n : {refs.callees.size(), refs.globals.size(), refs.strings.size()}) {
        u32 v = u32(n);
        raw(&v, 4);
    }
    for (const Function* c : refs.callees.list) raw(&c->src, 8);
    for (i32 g : refs.globals.list) raw(&kept.globals[g], 8);
    for (i32 s : refs.strings.list) raw(&s, 4);
    return out + encode_consts(f) + code;
}

// After code generation: hands the new code of unchanged functions back and makes the list of all functions of the program.
void Executable::join_kept(IR::Module& m) {
    auto code_of = [](const Function* f) { return static_cast<FuncCode*>(f->code); };
    for (Function* f : m.funcs)
        for (CallFix& c : code_of(f)->calls)
            while (c.target->alias) c.target = c.target->alias;
    kept.fresh.resize(m.funcs.size());
    (void)arena().before(kept.mark, nullptr);
    parallel_runs(m.funcs.size(), 64, m.funcs.size() * 2000, [&](usize, usize begin, usize end) {
        for (usize k = begin; k < end; ++k) {
            const Function& f = *m.funcs[k];
            String s = encode_kept(f, *code_of(&f));
            ++(s.empty() ? kept.dropped : kept.made);
            if (s.empty()) continue;
            if (kept.verify)
                if (auto it = kept.code.find(static_cast<const Func*>(f.src)); it != kept.code.end()) {
                    if (it->second != s) ++kept.differ, std::fprintf(stderr, "DIFFER %s\\n", f.name.c_str());
                    continue;
                }
            u64 head[2] = {reinterpret_cast<u64>(f.src), s.size()};
            kept.fresh[k] = String(reinterpret_cast<const char*>(head), 16) + s;
        }
    });
    UnorderedSet<const Function*> reached;
    Vec<Function*> work;
    auto visit = [&](Function* f) {
        while (f->alias) f = f->alias;
        if (reached.insert(f).second && f->code) work.push_back(f);
    };
    for (Function* f : m.funcs)
        if (f == m.main || f->name == "__ftl_exit" || f->name == "__stack_chk_fail" || f->name == "__ftl_ssp_init") visit(f);
    for (Function* f : m.layout)
        if (f->held && f->src && static_cast<const Func*>(f->src)->runtime
            && (f->name == "__ftl_exit" || f->name == "__stack_chk_fail" || f->name == "__ftl_ssp_init"))
            visit(f);
    while (!work.empty()) {
        Function* f = work.back();
        work.pop_back();
        for (const CallFix& c : code_of(f)->calls) visit(c.target);
        for (Function* t : f->fnptr_table) visit(t);
        for (const Reloc& r : code_of(f)->asm_calls)
            if (r.func) visit(r.func);
    }
    UnorderedSet<const Function*> listed(m.layout.begin(), m.layout.end());
    Vec<Function*> all;
    for (Function* f : m.layout)
        if (f->code && reached.contains(f)) all.push_back(f);
    for (Function* f : m.funcs)
        if (!listed.contains(f) && reached.contains(f)) all.push_back(f);
    m.funcs = std::move(all);
}

void Executable::take(IR::Function& f) {
''')
f='front/parser_impl.h'
sub(f,'''    void reopen_group();
''','''    void reopen_group();
    void note_trees();
''')
f='front/parser.cpp'
s=open(f).read(); i=s.index('#include'); s=s[:i]+'#include "ir/kept.h"\n'+s[i:]; open(f,'w').write(s)
sub(f,'''    if (parse_setup.report) parse_setup.report(parse_setup.more_arg, bodies_done_);
''','''    if (parse_setup.report) kept.needed = bodies_done_;
''')
sub(f,'''    if (tls_lazy_ && tls_lazy_->body->list().size() == 1
''','''    if (tls_lazy_ && !kept.on && tls_lazy_->body->list().size() == 1
''')
sub(f,'''void Parser::learn(void* self''','''// Before a fork: which functions are complete, and which of them the changed files may still change.
void Parser::note_trees() {
    kept.mark = fork_mark_, kept.strings = lx_.strings.size();
    kept.trees.clear();
    for (Func* f : prog_.funcs)
        if (f->body) kept.trees[f] = {f->body, f->body->clist().size(), u8(f->dispatcher || f->dispatch_of())};
    auto open = [&](Func* f, u8 how) {
        if (f && f->body) kept.trees[f] = {f->body, f->body->clist().size(), how};
    };
    for (auto& [k, info] : fp_dispatchers_) open(info.fn, 1);
    for (auto& [f, d] : dispatchers_) open(d, 1);
    for (auto& [f, n] : ids_built_) open(f, 1);
    for (Func* f : {dyn_typeid_, callable_mgr_, fp_wide_[0], fp_wide_[1]}) open(f, 1);
    for (Func* f : {exc_isa_, exc_end_, exc_free_, global_init_, tls_lazy_, statics_main_}) open(f, 2);
    for (HookId h : {HookId::rt_tls_init, HookId::rt_tls_fini}) open(runtime_func(h), 2);
}

void Parser::learn(void* self''')
sub(f,'''    p->fork_mark_ = arena().mark();
}''','''    p->fork_mark_ = arena().mark();
    p->note_trees();
}''')
sub(f,'''        fork_mark_ = arena().mark();
        parse_setup.serve(''','''        fork_mark_ = arena().mark();
        note_trees();
        parse_setup.serve(''')
f='front/sema_exceptions.cpp'
s=open(f).read(); i=s.index('#include'); s=s[:i]+'#include "ir/kept.h"\n'+s[i:]; open(f,'w').write(s)
sub(f,'''    if (prog_.uncaught && !catch_all_ && !has_coro_) {''','''    if (kept.on) {
        // Code kept for later builds: types that nothing catches yet may be caught then, and an open function may throw.
        prog_.has_handlers = true;
        for (Func* f : prog_.funcs)
            if (f->body && !f->strict_noexcept && f != exc_isa_ && f != exc_end_ && f != exc_free_
                && (!f->runtime || f->dispatcher || f->dispatch_of() || f == callable_mgr_ || f == tls_lazy_) && kept.open(f))
                f->may_throw = true;
    } else if (prog_.uncaught && !catch_all_ && !has_coro_) {''')
f='driver/main.cpp'
sub(f,'#include "ir/lower.h"\n','#include "ir/lower.h"\n#include "ir/kept.h"\n')
sub(f,'''    static void receive(int from, Vec<void*>& needed) {
        Vec<char> got;
''','''    static void receive(int from, Vec<void*>& needed) {
        String got;
''')
sub(f,'''got.insert(got.end(), part, part + n);
        close(from);
        needed.resize(got.size() / sizeof(void*));
        std::memcpy(needed.data(), got.data(), needed.size() * sizeof(void*));
    }''','''got.append(part, usize(n));
        close(from);
        if (got.size() < 8) return;
        StringView in = Ftl::kept.store.emplace_back(std::move(got));
        auto num = [&] {
            u64 v;
            std::memcpy(&v, in.data(), 8);
            in.remove_prefix(8);
            return v;
        };
        needed.resize(num());
        for (void*& p : needed) p = reinterpret_cast<void*>(num());
        while (!in.empty()) {
            auto* f = reinterpret_cast<const Ftl::Func*>(num());
            usize n = num();
            Ftl::kept.code[f] = in.substr(0, n);
            in.remove_prefix(n);
        }
        std::fprintf(stderr, "SERVER: code of %zu functions kept, %zu MB sent\\n", Ftl::kept.code.size(), Ftl::kept.store.back().size() >> 20);
    }''')
sub(f,'''    void report(const Vec<void*>& needed) {
        if (report_to < 0) return;
        auto* p = reinterpret_cast<const char*>(needed.data());
        for (usize left = needed.size() * sizeof(void*); left;) {
            ssize_t n = write(report_to, p, left);
            if (n <= 0) break;
            p += n, left -= usize(n);
        }
        close(exchange(report_to, -1));
    }''','''    static void report() {
        if (report_to < 0) return;
        auto send = [](const void* from, usize left) {
            for (auto* p = static_cast<const char*>(from); left;) {
                ssize_t n = write(report_to, p, left);
                if (n <= 0) return;
                p += n, left -= usize(n);
            }
        };
        u64 n = Ftl::kept.needed.size();
        send(&n, 8), send(Ftl::kept.needed.data(), n * 8);
        for (const String& s : Ftl::kept.fresh) send(s.data(), s.size());
        close(exchange(report_to, -1));
    }''')
sub(f,'''    int report_to = -1;
''','''    static inline int report_to = -1;
''')
s=open(f).read()
import re
i=s.index('parse_setup.report'); print(s[i-300:i+300])
sub(f,'''                if (!pack_path.empty()) Ftl::Backend::func_code_cache = &code;
''','''                if (!pack_path.empty()) Ftl::Backend::func_code_cache = &code;
                if (const char* k = std::getenv("FTLC_KEEP")) Ftl::kept.on = *k != '0', Ftl::kept.verify = *k == 'v';
                if (const char* k = std::getenv("FTLC_KEEP_INLINE")) Ftl::kept.inline_limit = usize(std::atoi(k));
''')
sub(f,'''    static void finished() {
''','''    static void finished() {
        if (Ftl::kept.on)
            std::fprintf(stderr, "AT kept code: %zu functions reused, %zu made to keep, %zu made for this build, %zu differ\\n",
                         Ftl::kept.reused.load(), Ftl::kept.made.load(), Ftl::kept.dropped.load(), Ftl::kept.differ.load());
        struct After {
            ~After() { report(); }
        } after;
''')
sub(f,'''    if (undefined_uses.empty()) release_ast();
''','''    if (undefined_uses.empty() && !Ftl::kept.on) release_ast();
''')
sub(f,'''    if (undefined_uses.empty() && Ftl::free_parser &&''','''    if (undefined_uses.empty() && Ftl::free_parser && !Ftl::kept.on &&''')
