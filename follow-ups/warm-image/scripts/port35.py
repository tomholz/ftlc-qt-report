exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='arch/x64/codegen.cpp'
sub(f,'''    void add_abs(const SymReloc& r) {
''','''    // Compile server: the same for all functions at once. Hashing and copying are done in parallel, places are given in order.
    // Two functions with the same bytes and references are one here too, but only if their references are the very same.
    void append_all(const Vec<Function*>& funcs) {
        struct Place {
            u64 hash = 0;
            usize relocs = 0, base = 0, first = 0, table = 0;
            Function* same = nullptr;
            Vec<i32> pooled;
        };
        auto code_of = [](const Function* f) -> FuncCode& { return *static_cast<FuncCode*>(f->code); };
        Vec<Place> at(funcs.size());
        auto each = [&](auto&& body) {
            parallel_runs(funcs.size(), 256, funcs.size() * 2000, [&](usize, usize begin, usize end) {
                for (usize k = begin; k < end; ++k) body(funcs[k], code_of(funcs[k]), at[k]);
            });
        };
        auto foldable = [&](const Function* f, const FuncCode& fc) { return f->fnptr_table.empty() && f->align <= 16 && fc.asm_calls.empty(); };
        auto words = [](const Function* f, const FuncCode& fc, const Vec<i32>& pooled, auto&& put) {
            put(fc.a.code.size()), put(fc.entry), put(fc.line_aligned);
            for (const SymReloc& r : fc.abs) {
                put(r.at), put(u64(r.pool ? pooled[r.index] : r.local ? f->local_const_globals[r.index] : r.index)), put(u64(r.addend));
                put(u64(r.is_string) | u64(r.tls) << 1 | u64(r.pool || r.local) << 2 | u64(r.code) << 3 | u64(r.rel) << 4);
            }
            for (const CallFix& c : fc.calls) put(c.at), put(c.target == f ? 0 : reinterpret_cast<u64>(c.target)), put(c.table);
        };
        for (usize k = 0; k < funcs.size(); ++k)
            for (PoolReq r : code_of(funcs[k]).pool) at[k].pooled.push_back(pool_global(r));
        each([&](Function* f, FuncCode& fc, Place& p) {
            for (const SymReloc& r : fc.abs) p.relocs += !(r.code && r.rel);
            p.relocs += fc.calls.size() + fc.asm_calls.size();
            if (!foldable(f, fc)) return;
            u64 h = fc.code_hash;
            words(f, fc, p.pooled, [&](u64 v) { h = std::rotl((h ^ v) * 0x9e3779b97f4a7c15ull, 29); });
            p.hash = h | 1;
        });
        auto equal = [&](usize i, usize j) {
            const FuncCode &x = code_of(funcs[i]), &y = code_of(funcs[j]);
            if (x.a.code.size() != y.a.code.size() || x.abs.size() != y.abs.size() || x.calls.size() != y.calls.size()) return false;
            Vec<u64> a, b;
            words(funcs[i], x, at[i].pooled, [&](u64 v) { a.push_back(v); });
            words(funcs[j], y, at[j].pooled, [&](u64 v) { b.push_back(v); });
            return a == b && (x.a.code.empty() || std::memcmp(x.a.code.data(), y.a.code.data(), x.a.code.size()) == 0);
        };
        UnorderedMap<u64, u32> twins;
        twins.reserve(funcs.size());
        usize pos = a.pos(), relocs = link.relocs.size();
        for (usize k = 0; k < funcs.size(); ++k) {
            Function* f = funcs[k];
            FuncCode& fc = code_of(f);
            Place& p = at[k];
            if (p.hash) {
                auto [it, fresh] = twins.try_emplace(p.hash, u32(k));
                if (!fresh && equal(k, it->second)) {
                    p.same = funcs[it->second], f->text_pos = p.same->text_pos;
                    continue;
                }
            }
            if (!f->fnptr_table.empty()) {
                p.table = pos = (pos + 7) & ~usize(7);
                f->table_pos = i64(pos), pos += 8 * f->fnptr_table.size(), relocs += f->fnptr_table.size();
            }
            const usize align = fc.line_aligned ? 64 : optimize && !fc.never ? 16 : 1;
            pos = (pos + align - 1) & ~(align - 1);
            if (fc.line_aligned) link.code_align = max<u32>(link.code_align, 64);
            if (f->align > 16) {
                while ((pos + fc.entry) % f->align) ++pos;
                link.code_align = max(link.code_align, f->align);
            }
            p.base = pos, p.first = relocs;
            f->text_pos = i64(pos + fc.entry);
            pos += fc.a.code.size(), relocs += p.relocs;
        }
        usize from = a.pos();
        a.code.resize(pos);
        parallel_runs((pos - from) >> 12, 64, (pos - from) / 16, [&](usize, usize begin, usize end) {
            usize last = end == (pos - from) >> 12 ? pos : from + (end << 12);
            std::memset(a.code.data() + from + (begin << 12), 0x90, last - from - (begin << 12));
        });
        link.relocs.resize(relocs);
        each([&](Function* f, FuncCode& fc, Place& p) {
            if (p.same) return;
            usize to = p.first - f->fnptr_table.size();
            for (usize k = 0; k < f->fnptr_table.size(); ++k) {
                u32 slot = u32(p.table + 8 * k);
                std::memset(a.code.data() + slot, 0, 8);
                link.relocs[to++] = {slot, link.pie ? RelocKind::FuncTable64 : RelocKind::FuncAbs32, false, -1, f->table_pos, f->fnptr_table[k]};
            }
            if (!fc.a.code.empty()) std::memcpy(a.code.data() + p.base, fc.a.code.data(), fc.a.code.size());
            for (SymReloc r : fc.abs) {
                r.at += u32(p.base);
                if (r.code) r.addend += i64(p.base);
                if (r.code && r.rel) {
                    a.patch32(r.at, u32(r.addend - i64(r.at) - 4));
                    continue;
                }
                if (r.pool) r.index = p.pooled[r.index];
                if (r.local) r.index = f->local_const_globals[r.index];
                Reloc& out = link.relocs[to++];
                if (r.image) out = {r.at, r.index < 0 ? RelocKind::ImageMark : RelocKind::ImageOff32, r.is_string, max(r.index, 0), r.addend};
                else out = {r.at, r.code ? RelocKind::Abs32Code : r.tls ? RelocKind::TpOff32 : r.rel ? RelocKind::Rel32 : RelocKind::Abs32,
                            r.is_string, r.index, r.addend};
            }
            for (const CallFix& c : fc.calls)
                link.relocs[to++] = {u32(c.at + p.base), !c.table ? RelocKind::CallRel32 : link.pie ? RelocKind::TableRel32 : RelocKind::TableAbs32,
                                     false, -1, 0, c.target};
            for (Reloc r : fc.asm_calls) r.at += u32(p.base), link.relocs[to++] = r;
        });
    }

    void add_abs(const SymReloc& r) {
''')
sub(f,'''    for (Function* f : ran_ ? order : m.funcs) {
        img.append''','''    const bool at_once = kept.on && !ran_ && !opts_.debug && !opts_.symbols && !func_code_cache;
    if (at_once) img.append_all(m.funcs);
    for (Function* f : ran_ ? order : m.funcs) {
        if (at_once) break;
        img.append''')
