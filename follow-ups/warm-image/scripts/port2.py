f='driver/main.cpp'; s=open(f).read()
a=s.index('        if (mixed || n_front < units->size()) {\n            Vec<Unit> by_lang;'); b=s.index('        if (n_front == units->size() || std::getenv("FTLC_TAIL_ORDER_ONLY"))')
s=s[:a]+'''        if (n_front == units->size() && mixed) {
            Vec<Unit> by_lang;
            for (int c = 1; c >= 0; --c)
                for (Unit& u : *units)
                    if (u.cxx == (c == 1)) by_lang.push_back(std::move(u));
            units->swap(by_lang);
        } else if (n_front < units->size()) {
            // Compile server: C files, C++ files, C files named in FTLC_C_LATE=<part of a path>[:...], then the tail in the
            // order of FTLC_TAIL. FTLC_C_LAST=1: all C files after the tail, as in a build without a server.
            static const bool c_last = std::getenv("FTLC_C_LAST") != nullptr;
            String late = std::getenv("FTLC_C_LATE") ? std::getenv("FTLC_C_LATE") : "";
            auto is_late = [&](const Unit& u) {
                bool yes = false;
                for (usize a = 0; a < late.size();) {
                    usize e = min(late.find(':', a), late.size());
                    yes |= e > a && (u.shown + " " + u.path).contains(late.substr(a, e - a));
                    a = e + 1;
                }
                return yes;
            };
            Vec<Pair<Pair<int, usize>, usize>> at;
            for (usize k = 0; k < units->size(); ++k) {
                const Unit& u = (*units)[k];
                int group = in_tail(u) ? 3 : u.cxx ? 1 : c_last ? 4 : is_late(u) ? 2 : 0;
                at.push_back({{group, group == 3 ? tail_names.find(":" + u.path + ":") : k}, k});
            }
            sort(at);
            Vec<Unit> by_lang;
            for (auto& [key, k] : at) by_lang.push_back(std::move((*units)[k]));
            n_front = usize(count_if(at, [](const auto& p) { return p.first.first < 3; }));
            units->swap(by_lang);
        }
'''+s[b:]
open(f,'w').write(s)
