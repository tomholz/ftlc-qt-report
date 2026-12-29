struct Tail {
    Vec<Unit>* units = nullptr;
    IncludePlan* plan = nullptr;
    Ftl::LexResult* lx = nullptr;
    Options* opt = nullptr;
    Vec<u8>*unit_langs = nullptr, *unit_common = nullptr, *unit_contracts = nullptr;
    usize next = 0, first = 0, n_tail = 0, token_room = 0;
    bool intrinsics = false, parent = false, serving = false;
    int report_to = -1;
    Vec<Pair<String, struct stat>> prefix_files;
    static inline String reply_path, pack_path, pack;
    // Machine code of the last build, per function, keyed by the function's IR and what it depends on (as for --cache).
    static inline Ftl::Backend::FuncCodeCache code;

    // Forks a copy that goes on compiling and later sends `needed` through a pipe. Returns the process id, 0 in the copy.
    int fork_reporting(int& from) {
        int ends[2];
        if (pipe(ends) != 0) Ftl::fatal("FTLC_SERVE: no pipe");
        int pid = Ftl::fork_compiler();
        close(ends[pid ? 1 : 0]);
        if (pid) from = ends[0];
        else report_to = ends[1];
        return pid;
    }
    static void receive(int from, Vec<void*>& needed) {
        Vec<char> got;
        char part[65536];
        for (ssize_t n; (n = read(from, part, sizeof part)) > 0;) got.insert(got.end(), part, part + n);
        close(from);
        needed.resize(got.size() / sizeof(void*));
        std::memcpy(needed.data(), got.data(), needed.size() * sizeof(void*));
    }
    void report(const Vec<void*>& needed) {
        if (report_to < 0) return;
        auto* p = reinterpret_cast<const char*>(needed.data());
        for (usize left = needed.size() * sizeof(void*); left;) {
            ssize_t n = write(report_to, p, left);
            if (n <= 0) break;
            p += n, left -= usize(n);
        }
        close(exchange(report_to, -1));
    }

    bool scout(Vec<void*>& needed) {
        first = next;
        Ftl::stamp("server: C++ files analysed");
        if (std::getenv("FTLC_SERVE_CODE")) pack_path = String(std::getenv("FTLC_SERVE")) + ".pack", code.salt = "server";
        int from = -1, pid = fork_reporting(from);
        if (!pid) {
            if (!pack_path.empty()) Ftl::Backend::func_code_cache = &code;
            return false;
        }
        receive(from, needed);
        std::fprintf(stderr, "SERVER: the first program needs %zu bodies, after %.3f s\n", needed.size(), Ftl::since_fork());
        parent = true, scout_pid = pid;
        // C files before the tail
        auto turn = [&](auto& v) { if (v.size() == units->size()) std::rotate(v.begin() + first, v.begin() + first + n_tail, v.end()); };
        turn(*unit_langs), turn(*unit_common), turn(*unit_contracts), turn(*units);
        return true;
    }
    int scout_pid = 0;
    bool at_tail() const { return next == units->size() - n_tail; }

    void wait_for(int pid) {
        int status = 0;
        waitpid(pid, &status, 0);
        std::fprintf(stderr, "SERVER: copy done in %.3f s, status %d\n", Ftl::since_fork(), status);
        if (status && !reply_path.empty())
            if (FILE* r = std::fopen(reply_path.c_str(), "w")) std::fprintf(r, "%d\n", status), std::fclose(r);
        struct stat st;
        if (!pack_path.empty() && stat(pack_path.c_str(), &st) == 0) load_pack();
    }

    void serve(void (*learn)(void*, const Vec<void*>&), void* parser) {
        const char* fifo = std::getenv("FTLC_SERVE");
        if (!fifo) Ftl::fatal("FTLC_TAIL without FTLC_SERVE");
        auto note = [&](const String& p) {
            struct stat st;
            if (stat(p.c_str(), &st) == 0) prefix_files.push_back({p, st});
        };
        for (u32 f : plan->pushed) note(plan->paths[f]);
        for (usize k = 0; k < next; ++k) note((*units)[k].path);
        wait_for(scout_pid);
        std::fprintf(stderr, "SERVER 0: ready\n");
        for (;;) {
            FILE* in = std::fopen(fifo, "r");
            if (!in) Ftl::fatal("FTLC_SERVE: cannot open '%s'", fifo);
            char out[4096], reply[4096], more_env[4096] = "";
            int n = std::fscanf(in, "%4095s %4095s %4095s", out, reply, more_env);
            std::fclose(in);
            if (n >= 1 && StringView(out) == "quit") _exit(0);
            if (n < 2) continue;
            for (auto& [path, was] : prefix_files) {
                struct stat st;
                if (stat(path.c_str(), &st) != 0 || st.st_size != was.st_size || st.st_mtim.tv_sec != was.st_mtim.tv_sec
                    || st.st_mtim.tv_nsec != was.st_mtim.tv_nsec) {
                    std::fprintf(stderr, "SERVER: '%s' changed: restart\n", path.c_str());
                    if (FILE* r = std::fopen(reply, "w")) std::fprintf(r, "restart\n"), std::fclose(r);
                    _exit(3);
                }
            }
            reply_path = reply;
            int from = -1, pid = fork_reporting(from);
            if (pid == 0) {
                parent = false, serving = true;
                opt->output = out;
                for (char* kv = std::strtok(more_env, ","); kv; kv = std::strtok(nullptr, ",")) putenv(strdup(kv));
                if (!pack_path.empty()) Ftl::Backend::func_code_cache = &code;
                if (const char* j = std::getenv("FTLC_CHILD_JOBS")) Ftl::set_jobs(std::atoi(j));
                return;
            }
            Vec<void*> needed;
            receive(from, needed);
            wait_for(pid);
            std::fprintf(stderr, "SERVER: that build analysed %zu more bodies of the server's files\n", needed.size());
            if (!needed.empty()) learn(parser, needed), std::fprintf(stderr, "SERVER: learnt them\n");
        }
    }

    void load_pack() {
        code.old.clear(), pack.clear();
        if (Ftl::read_regular_file(pack_path, pack) && !Ftl::BuildCache::decode_pack(pack, code.old)) code.old.clear();
        std::fprintf(stderr, "SERVER code of %zu functions, %zu MB\n", code.old.size(), pack.size() >> 20);
    }
    static void finished() {
        std::fprintf(stderr, "AT program written %.3f s; code: %zu reused, %zu generated\n", Ftl::since_fork(), code.hits.load(), code.misses.load());
        if (!reply_path.empty())
            if (FILE* r = std::fopen(reply_path.c_str(), "w")) std::fprintf(r, "0\n"), std::fclose(r);
        if (!pack_path.empty() && (code.misses.load() || code.old.empty()))
            Ftl::BuildCache::put_atomic(pack_path, Ftl::BuildCache::encode_pack(code.fresh));
    }

    void add_unit(Unit& u) {
        if (u.fresh) {
            String owned;
            StringView body = read_included(u.path.c_str(), owned);
            u.src = owned.empty() ? String(body) : std::move(owned);
        }
        u.scan = scan_text(u.src, false);
        String own = u.predefs, forced = take_forced_includes(own);
        IncludeFiles inc{u.include_dirs, u.quote_count};
        resolve_forced(forced, inc, u.cxx);
        own += forced;
        auto t = std::ranges::find(plan->targets, isa_predefs(pragma_target_isa(u.src, u.isa, u.scan.pragmas)));
        if (t == plan->targets.end()) Ftl::fatal("restart the compile server: '%s' has new instruction set options", u.path.c_str());
        usize s = 0;
        Pair<Vec<String>, usize> search{u.include_dirs, u.quote_count};
        while (s < plan->searches.size() && (plan->searches[s] != search || plan->search_cxx[s] != u.cxx)) ++s;
        if (s == plan->searches.size()) plan->searches.push_back(std::move(search)), plan->search_cxx.push_back(u.cxx);
        plan->add_late_unit({u32(t - plan->targets.begin()), 0, 0,
                             intrinsics && may_include_intrinsics(u.src, u.scan.includes, !u.include_dirs.empty(), u.predefs),
                             u.shown.empty() ? u.path : u.shown,
                             !u.fresh && !u.shown.empty() && canonical_path(u.shown) != u.path ? u.path : String()},
                            own, u.src, u32(s));
    }
    bool more(Vec<Ftl::Token>& toks) {
        if (next == units->size()) return false;
        // The tail one language run at a time
        usize to = next + 1;
        while (to < units->size() && (*units)[to].cxx == (*units)[next].cxx) ++to;
        bool cxx = (*units)[next].cxx;
        for (; next < to; ++next) add_unit((*units)[next]);
        UnorderedSet<String> had;
        if (serving) had.insert(lx->includes.begin(), lx->includes.end());
        Ftl::lex_more(*lx, plan, next == units->size(), toks);
        if (serving)
            for (const String& h : lx->includes)
                if (!had.contains(h) && Ftl::builtin_header(h, cxx, true))
                    Ftl::fatal("restart the compile server: the changed files are the first to include <%s>", h.c_str());
        Ftl::stamp(cxx ? "read C++ files" : "read C files");
        return true;
    }
};
