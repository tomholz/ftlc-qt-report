exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/sema_templates.cpp'
sub(f,'''    bool r = build_fn_dispatchers();
''','''    f64 t0 = since_fork();
    dispatch_stats[0] = dispatch_stats[1] = 0;
    bool r = build_fn_dispatchers();
    if (fork_mark_ && since_fork() - t0 > 0.005)
        std::fprintf(stderr, "AT    dispatchers of function pointers: %zu rebuilt, %zu cases, from %.3f to %.3f s\\n", dispatch_stats[0],
                     dispatch_stats[1], t0, since_fork());
''')
sub(f,'''        finish_polymorphism();
''','''        f64 t0 = since_fork();
        finish_polymorphism();
        if (fork_mark_ && since_fork() - t0 > 0.005)
            std::fprintf(stderr, "AT    dispatchers of virtual calls: from %.3f to %.3f s\\n", t0, since_fork());
''')
sub('support/common.h','inline usize rebuild_stats[2];','inline usize rebuild_stats[2], dispatch_stats[2];')
sub('front/sema_funcptr.cpp','''        changed = true;
        Func* d = info.fn;
''','''        changed = true;
        ++dispatch_stats[0], dispatch_stats[1] += all->size();
        Func* d = info.fn;
''')
f='front/sema_exceptions.cpp'
sub(f,'''    if (kept.on) {
        // Code kept''','''    stamp("   exc: end of a handler");
    if (kept.on) {
        // Code kept''')
