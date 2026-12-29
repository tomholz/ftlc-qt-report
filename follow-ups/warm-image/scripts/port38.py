exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser.cpp'
sub(f,'''    for (auto [f, first] : asm_same_func_) link_to(first, f, true);
''','''    if (kept.on) std::fprintf(stderr, "AT    end: %zu functions, %zu variables\\n", prog_.funcs.size(), prog_.globals.size()), stamp("   end: a1");
    for (auto [f, first] : asm_same_func_) link_to(first, f, true);
''')
sub(f,'''    if (user_malloc_ && runtime_func("__ftl_um_all"))
''','''    stamp("   end: a2");
    if (user_malloc_ && runtime_func("__ftl_um_all"))
''')
sub(f,'''    prog_.roots.push_back(rt(HookId::rt_exit));
''','''    stamp("   end: a3");
    prog_.roots.push_back(rt(HookId::rt_exit));
''')
sub(f,'''    lint_end();
''','''    stamp("   end: b1");
    lint_end();
''')
sub(f,'''    if (!nx_classes_.empty()) check_noexcept_moves();
''','''    if (!nx_classes_.empty()) check_noexcept_moves();
    stamp("   end: b2");
''')
f='ir/lower.cpp'
sub(f,'''        LoweredRefs top;
        if (kept.on)''','''        LoweredRefs top;
        stamp("   lower: v1");
        if (kept.on)''')
sub(f,'''        state_program(bodies);
''','''        state_program(bodies);
        stamp("   lower: v2");
''')
