exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='arch/x64/codegen.cpp'
sub(f,'''            ++(s.empty() ? kept.dropped : kept.made);
''','''            ++(s.empty() ? kept.dropped : kept.made);
            static const bool say = std::getenv("FTLC_KEEP_LOG") != nullptr;
            if (say && s.empty()) [[unlikely]] {
                const Func* src = static_cast<const Func*>(f.src);
                const Kept::Tree* t = src ? kept.tree(src) : nullptr;
                std::fprintf(stderr, "NOTKEPT %s %s\\n", !src ? "nosrc" : f.keepable ? "refs" : !t ? (kept.old(src) ? "nobody" : "new") : t->open > 1 ? "machinery" : t->body != src->body ? "newbody" : "items", f.name.c_str());
            }
''')
