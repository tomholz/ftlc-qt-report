exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser.cpp'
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
