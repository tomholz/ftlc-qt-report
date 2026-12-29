exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/sema_exceptions.cpp','t.settled = kept.whole(f);','t.settled = !kept.open(f);')
sub('arch/x64/codegen.cpp','''                    if (it->second != s) ++kept.differ, std::fprintf(stderr, "DIFFER %s\\n", f.name.c_str());
''','''                    if (it->second != s) {
                        usize at = 0;
                        while (at < s.size() && at < it->second.size() && s[at] == it->second[at]) ++at;
                        ++kept.differ, std::fprintf(stderr, "DIFFER %s: %zu, was %zu bytes, from %zu\\n", f.name.c_str(), s.size(),
                                                    it->second.size(), at);
                        if (const char* d = std::getenv("FTLC_KEEP_DUMP"))
                            for (auto [end, what] : {Pair<const char*, StringView>{".new", s}, {".old", it->second}})
                                if (FILE* o = std::fopen((String(d) + "/" + f.name + end).c_str(), "w"))
                                    std::fwrite(what.data(), 1, what.size(), o), std::fclose(o);
                    }
''')
