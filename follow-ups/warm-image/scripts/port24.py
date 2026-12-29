exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser.cpp'
sub(f,'''    if (cxx() || unit_langs_) check_template_names();
''','''    stamp("   end: bodies drained");
    if (cxx() || unit_langs_) check_template_names();
''')
sub(f,'''        finish_exceptions();
    }
    exc_current_body();
''','''        stamp("   end: before exceptions");
        finish_exceptions();
        stamp("   end: exceptions");
    }
    exc_current_body();
''')
sub(f,'''    drain_lazy();
    finish_gates();
    if (!fp_cast''','''    drain_lazy();
    stamp("   end: main and start-up code");
    finish_gates();
    stamp("   end: gates");
    if (!fp_cast''')
f='front/sema_exceptions.cpp'
sub(f,'''    Vec<Pair<Func*, Vec<Func*>>> graph;
''','''    stamp("   exc: before the call graph");
    Vec<Pair<Func*, Vec<Func*>>> graph;
''')
sub(f,'''    UnorderedMap<Func*, Vec<u32>> callers;
''','''    stamp("   exc: call graph");
    UnorderedMap<Func*, Vec<u32>> callers;
''')
sub(f,'''    auto spread = [&]''','''    stamp("   exc: callers");
    auto spread = [&]''')
sub('front/parser.cpp','''        settle_bodies();
        settling_ = true;
''','''        stamp("   end: begins");
        settle_bodies();
        stamp("   end: bodies settled");
        settling_ = true;
''')
f='ir/lower.cpp'
sub(f,'''        LoweredRefs top;
        u64 bodies = 0;
''','''        stamp("   lower: variables");
        LoweredRefs top;
        u64 bodies = 0;
''')
sub(f,'''        LowerTrees trees;
        if (drop_trees) trees.plan''','''        stamp("   lower: functions");
        LowerTrees trees;
        if (drop_trees) trees.plan''')
sub(f,'''        if (opts.reached)
            for''','''        stamp("   lower: reached");
        if (opts.reached)
            for''')
