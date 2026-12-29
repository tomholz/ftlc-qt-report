exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('ir/ir.h','held = false, anchored = false, keepable = false;','held = false, anchored = false, keepable = false, bare = false;')
f='ir/ir.h'
s=open(f).read(); import re

f='ir/lower.cpp'
sub(f,'''    static const Node& node_of(const Func* f) { return *static_cast<const Node*>(f->lower_node); }
''','''    // Compile server: a copy keeps the nodes of the functions it was made with here; writing to them would copy their pages.
    inline static Vec<void*> kept_nodes;
    static void*& node_slot(const Func* f) {
        return f->kept_at && !kept_nodes.empty() ? kept_nodes[f->kept_at - 1] : const_cast<Func*>(f)->lower_node;
    }
    static const Node& node_of(const Func* f) { return *static_cast<const Node*>(node_slot(f)); }
''')
s=open(f).read()
assert s.count('std::atomic_ref<void*> slot(f->lower_node);')==2
s=s.replace('std::atomic_ref<void*> slot(f->lower_node);','std::atomic_ref<void*> slot(LowerShared::node_slot(f));')
s=s.replace('return f->lower_node ? LowerShared::node_of(f).irf : nullptr;','return LowerShared::node_slot(f) ? LowerShared::node_of(f).irf : nullptr;')
open(f,'w').write(s)
sub(f,'''            kept.globals = prog.globals;
''','''            kept.globals = prog.globals;
            u64 found = 0, made = 0, taken = 0, fresh = 0;
''')
sub(f,'''        LoweredRefs top;
        u64 bodies = 0;
''','''        LoweredRefs top;
        if (kept.on) LowerShared::kept_nodes.assign(kept.trees.size(), nullptr);
        u64 bodies = 0;
''')
sub(f,'''                parallel_for(iota_order(wave.size()), wave.size() * 200 * work_ns, [&](u32 k) {
                    Lowerer l(sh, *wave[k].refs);
                    if (wave[k].irf->held) l.take_kept(wave[k].f, wave[k].irf);
                    else l.lower_func(wave[k].f, wave[k].irf);
                });
''','''                Vec<LowerShared::Work> held;
                std::erase_if(wave, [&](const LowerShared::Work& w) { return w.irf->held && !w.irf->alias && (held.push_back(w), true); });
                u64 t0 = loop_clock();
                parallel_for(iota_order(wave.size()), wave.size() * 200 * work_ns, [&](u32 k) {
                    Lowerer l(sh, *wave[k].refs);
                    l.lower_func(wave[k].f, wave[k].irf);
                });
                fresh += loop_clock() - t0;
                if (held.empty()) continue;
                if (!kept.parts) {
                    t0 = loop_clock();
                    Vec<Func*> more = kept_closure(held);
                    found += loop_clock() - t0, t0 = loop_clock();
                    add_kept(sh, more, held);
                    made += loop_clock() - t0;
                }
                t0 = loop_clock();
                parallel_runs(held.size(), 64, held.size() * 2000, [&](usize, usize begin, usize end) {
                    for (usize k = begin; k < end; ++k) Lowerer(sh, *held[k].refs).take_kept(held[k].f, held[k].irf);
                });
                taken += loop_clock() - t0;
''')
sub(f,'''        LowerTrees trees;
        if (drop_trees) trees.plan''','''        if (kept.on) stamp("   lower: functions");
        LowerTrees trees;
        if (drop_trees) trees.plan''')
s=open(f).read(); s=s.replace('''        stamp("   lower: functions");
        if (kept.on) stamp("   lower: functions");
''','''        stamp("   lower: functions");
''')
a=s.index('u64 found = 0, made = 0'); b=s.index('        stamp("   lower: functions");',a)
# close of the kept.on block is just before the stamp
c=s.rindex('        }\n',a,b)
s=s[:c]+'''            std::fprintf(stderr, "AT    lower: new functions %.3f s; kept ones: found %.3f, made %.3f, taken %.3f\\n", f64(fresh) / 1e9, f64(found) / 1e9,
                         f64(made) / 1e9, f64(taken) / 1e9);
'''+s[c:]
s=s.replace('''    void take_kept(Func* f, Function* irf) {
''','''    // The kept functions that `from` and what they reach call, without those that have a node already.
    static Vec<Func*> kept_closure(const Vec<LowerShared::Work>& from) {
        static Vec<u8> seen;
        if (seen.empty()) seen.assign(kept.trees.size(), 0);
        Vec<Func*> all, wave;
        for (const LowerShared::Work& w : from) wave.push_back(w.f), seen[w.f->kept_at - 1] = 1;
        while (!wave.empty()) {
            Vec<Vec<Func*>> next(wave.size() / 256 + 1);
            parallel_runs(next.size(), 1, wave.size() * 300, [&](usize, usize begin, usize end) {
                for (usize part = begin; part < end; ++part) {
                    auto visit = [&](Func* c) {
                        while (c->link) c = c->link;
                        if (!c->kept_at || std::atomic_ref<u8>(seen[c->kept_at - 1]).exchange(1, std::memory_order_relaxed)) return;
                        if (!LowerShared::node_slot(c) && !kept.find(c).empty()) next[part].push_back(c);
                    };
                    for (usize k = part * 256; k < min(wave.size(), part * 256 + 256); ++k) {
                        StringView s = kept.find(wave[k]);
                        u32 n;
                        std::memcpy(&n, s.data(), 4);
                        for (u32 i = 0; i < n; ++i) {
                            Func* c;
                            std::memcpy(&c, s.data() + 12 + 8 * i, 8);
                            visit(c);
                        }
                        for (auto [id, t] : wave[k]->rare.get().fp_table) visit(t);
                    }
                }
            });
            wave.clear();
            for (Vec<Func*>& v : next) wave.insert(wave.end(), v.begin(), v.end());
            all.insert(all.end(), wave.begin(), wave.end());
        }
        return all;
    }
    // Gives them nodes, all at once: nothing else is running. The functions stay `bare` until new code calls them.
    static void add_kept(LowerShared& sh, const Vec<Func*>& more, Vec<LowerShared::Work>& held) {
        usize base = sh.node.size(), was = held.size();
        sh.node.resize(base + more.size()), held.resize(was + more.size());
        auto* refs = new LoweredRefs[more.size() + 1];
        parallel_runs(more.size(), 256, more.size() * 1000, [&](usize, usize begin, usize end) {
            for (usize k = begin; k < end; ++k) {
                Func* f = more[k];
                Function* irf = arena().make<Function>();
                irf->name = String(interner().name(f->name));
                irf->is_runtime = f->runtime, irf->c_runtime = f->c_runtime;
                if (!sh.prog.fn_align.empty())
                    if (auto it = sh.prog.fn_align.find(f); it != sh.prog.fn_align.end()) irf->align = it->second;
                irf->src = f, irf->held = irf->undefined = irf->bare = true;
                sh.node[base + k] = {f, irf, refs + k};
                held[was + k] = {f, irf, refs + k};
                LowerShared::node_slot(f) = arena().make<LowerShared::Node>(LowerShared::Node{irf, u32(base + k)});
            }
        });
    }
    void complete(Func* f, Function* irf) {
        if (!std::atomic_ref<bool>(irf->bare).load(std::memory_order_acquire)) return;
        Function* full = serve_ir_function(f);
        full->held = full->undefined = full->bare = true;
        Guard lock(sh_.mu);
        if (!irf->bare) return;
        full->anchored = irf->anchored, full->code = irf->code;
        std::swap(full->fnptr_table, irf->fnptr_table);
        *irf = std::move(*full);
        std::atomic_ref<bool>(irf->bare).store(false, std::memory_order_release);
    }
    void take_kept(Func* f, Function* irf) {
''')
s=s.replace('''        Function* g = main_node(f, &at);
        if (!src_ || !f->body) return g;
''','''        Function* g = main_node(f, &at);
        complete(f, g);
        if (!src_ || !f->body) return g;
''')
open(f,'w').write(s)
