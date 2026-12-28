#!/usr/bin/env python3
"""resolve.py <tree>...: settle the conflicts that merge3.sh leaves, the same way in every tree. Each entry: a text found in the block's "ours" side -> the replacement."""
import re, sys, pathlib
R = [
 ("empty_over_data(et", """                put_text(base + off, s, et->size);
            } else if (et->is_aggregate() && (overlapped_empty(ty, off, et) || empty_over_data(et, base + off))) {
"""),
 ("subobject_text(rl.target->ty", """    } else if (a.fn()) {
        val = interner().name(a.fn()->name);
    } else if (!a.ref && a.obj() && a.obj()->crelocs().size() == 1 && a.obj()->crelocs()[0].target
               && (!a.obj()->crelocs()[0].addend || a.obj()->crelocs()[0].target->ty->is_struct())) {
        const auto& rl = a.obj()->crelocs()[0];
        val = "(& " + String(interner().name(rl.target->name)) + subobject_text(rl.target->ty, rl.addend, pointee_at(a.obj()->ty, rl.offset)) + ")";
        if (a.obj()->ty->is_struct()) val = Types::gxx_display(Types::unqual(a.obj()->ty)) + "{" + val + "}";
"""),
 ("if (vt && vt->is_enum && !a.vph", "    if (vt && vt->is_enum && !a.vph && !a.obj() && !a.fn()) {\n"),
 ("parse_setup.reads_partial = &plan", """            parse_setup.reads_partial = &plan.unit_reads_partial;
            if (!spliced_known) spliced = scan_text(src), spliced_known = true;
"""),
 ("bool pair_waits", """    // std::pair's explicit(...) asks about its members: wait while a member's class is not defined yet.
    static const u32 pair_sym = interner().intern("pair");
    bool pair_waits = td->runtime && td->name == pair_sym && decl_types_lazy_ && !in_runtime()
        && any_of(args, [](const TArg& a) { return a.ty && a.ty->is_struct() && a.ty->sd && !a.ty->sd->complete; });
    bool on_demand = !grows && ((decl_types_lazy_ && !td->runtime) || pair_waits || lib_instance_waits(td, args)
                                || (td->runtime && td->is_class && !defining_.empty() && lazy_mark(td) == 2));
"""),
 ("auto build_arm", """        if (table) d->rare.own().fp_table.push_back({0, arm_of(nullptr)});
        auto build_arm = [&](Func* f) {
"""),
 ("fp_table.push_back({func_ids_[f], t});\n                return", """                d->rare.own().fp_table.push_back({func_ids_[f], t});
                return;
"""),
 ("token_room_ += max", """        // Template instances of the program's own code append too (glaze needs millions of tokens): scale with it.
        token_room_ += max<usize>(usize{1} << 22, 4 * (toks_.size() - user_start));
        usize room = toks_.size() + token_room_ + min<usize>(lx.plugin_attrs.size() * 16384, usize{1} << 22);
        if (room > UINT32_MAX) fatal("too many tokens: a compile holds at most 4G (token positions are 32-bit)");
        toks_.reserve(room);
"""),
 ("bool dispatchers_counted", """    bool dispatchers_counted();
    bool defer_dispatchers_ = false;
    void attach_late_template_definition(Func* f, bool same_params = false);
"""),
 ("reads_partial = true;", """            if (auto e = empty_reads.find(m); e != empty_reads.end() && !is_defined(e->second)) reads_partial = true;
            if (u32 u = unit_read_of.of(read_file[m]); m != n && u && u != m) continue;
"""),
 ("empty_reads[n] = bg", """        if (bg && is_defined(bg)) empty_reads[n] = bg;
        if (bg && is_defined(bg)) unit_read_of.note(id, n);
"""),
]
for t in sys.argv[1:]:
    for f in pathlib.Path(t, "src").rglob("*"):
        if not f.is_file(): continue
        s = f.read_bytes()
        if b"\n<<<<<<< 0.5.0\n" not in s: continue
        s = s.decode()
        def sub(m):
            for k, v in R:
                if k in m[1]: return v
            print("UNRESOLVED", f); return m[0]
        f.write_text(re.sub(r"(?ms)^<<<<<<< 0\.5\.0\n.*?^=======\n(.*?)^>>>>>>> ours\n", sub, s)); print("resolved", f)
