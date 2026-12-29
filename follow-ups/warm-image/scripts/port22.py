exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='ir/ir.h'
s=open(f).read(); i=s.index('[[nodiscard]] inline Function* find_function'); j=s.index('    return found;',i)
s=s[:j]+'''    if (!found)
        for (Function* f : m.layout)
            if (f->name == name) return f;
'''+s[j:]; open(f,'w').write(s)
sub('ir/lower.cpp','''                    if (kept.in_part(f)) l.func_of(f);
''','''                    if (kept.in_part(f)) l.func_of(f);
                for (Func* r : prog.roots) l.func_of(r);
''')
sub('front/parser.cpp','''    for (HookId h : {HookId::rt_tls_init''','''    // Their code is made by hand and names other functions.
    for (const char* n : {"setjmp", "longjmp", "sigsetjmp", "__ftl_host_entry", "__ftl_fnptr_raw", "__ftl_sig_tramp", "__ftl_clone",
                          "__ftl_spawn_clone", "__ftl_vdso_call", "memset", "memcpy", "memmove"})
        open(runtime_func(n), 2);
    for (HookId h : {HookId::rt_tls_init''')
# the kept code of a function whose tree was made again is out of date
sub('front/parser.cpp','''    kept.trees.clear();
''','''    auto before = exchange(kept.trees, {});
''')
sub('front/parser.cpp','''HookId::rt_tls_fini}) open(runtime_func(h), 2);
''','''HookId::rt_tls_fini}) open(runtime_func(h), 2);
    usize out = 0;
    std::erase_if(kept.code, [&](const auto& e) {
        auto was = before.find(e.first);
        const Kept::Tree* t = kept.tree(e.first);
        bool same = was != before.end() && t && t->body == was->second.body && t->items == was->second.items;
        return out += !same, !same;
    });
    if (out) std::fprintf(stderr, "SERVER: kept code of %zu functions is out of date\\n", out);
''')
