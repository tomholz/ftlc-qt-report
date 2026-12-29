exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='ir/kept.h'
sub(f,'''    Vec<String> fresh;     // code to hand back
''','''    Vec<String> fresh, filled;  // code to hand back: from this copy, from its copies
''')
f='ir/lower.cpp'
sub(f,'''            irf->anchored = kept.parts != 0;
''','''            irf->anchored = kept.parts && f->body && !small(f);
''')
f='driver/main.cpp'
sub(f,'''        kept.fresh = std::move(got);
''','''        kept.filled = std::move(got);
''')
sub(f,'''        for (const String& s : Ftl::kept.fresh) send''','''        for (const String& s : Ftl::kept.filled) send(s.data(), s.size());
        for (const String& s : Ftl::kept.fresh) send''')
sub(f,'''        Tail::fill(prog);
        if (!Ftl::kept.parts) Tail::report(), _exit(0);
''','''        // Then a whole build, for the functions that turn out to be missing; it writes no program.
        Tail::fill(prog);
''')
sub(f,'''    if (Ftl::kept.parts) Tail::report(), _exit(0);
''','''    if (Ftl::kept.parts || Ftl::kept.filling) Tail::report(), _exit(0);
''')
