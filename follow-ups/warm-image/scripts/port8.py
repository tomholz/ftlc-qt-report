exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
M='driver/main.cpp'
sub(M,"Compile server: C++ files, the tail in the order of FTLC_TAIL, C files. The server itself swaps the last two.","Compile server: C++ files, C files, then the tail in the order of FTLC_TAIL.")
sub(M,"int group = in_tail(u) ? 1 : u.cxx ? 0 : 2;\n                at.push_back({{group, group == 1 ? ","int group = in_tail(u) ? 2 : u.cxx ? 0 : 1;\n                at.push_back({{group, group == 2 ? ")
sub(M,"return p.first.first < 1; }));\n            tail.n_tail = usize(count_if(at, [](const auto& p) { return p.first.first == 1; }));","return p.first.first < 2; }));\n            tail.n_tail = units->size() - n_front;")
s=open(M).read()
a=s.index('    bool scout(Vec<void*>& needed) {'); b=s.index('    void wait_for(int pid) {'); s=s[:a]+s[b:]
s=s.replace('        wait_for(scout_pid);\n','        first = next;\n        if (std::getenv("FTLC_SERVE_CODE")) pack_path = String(fifo) + ".pack", code.salt = "server";\n')
s=s.replace('        parse_setup.scout = [](void* t, Vec<void*>& needed) { return static_cast<Tail*>(t)->scout(needed); };\n','')
s=s.replace('        parse_setup.at_tail = [](void* t) { return static_cast<Tail*>(t)->at_tail(); };\n','')
s=s.replace('    Vec<u8>*unit_langs = nullptr, *unit_common = nullptr, *unit_contracts = nullptr;\n','').replace('        tail.unit_langs = &unit_langs, tail.unit_common = &unit_common, tail.unit_contracts = &unit_contracts;\n','')
s=s.replace('n_tail = 0, token_room = 0;','n_tail = 0;').replace('''        usize later_text = look.text.size();
        parse_setup.more_room = (usize{1} << 22) + (tail.token_room = later_text / 2);
''','''        parse_setup.more_room = usize{1} << 22;
''').replace('bool intrinsics = false, parent = false, serving = false;','bool intrinsics = false, serving = false;').replace('parent = false, serving = true;','serving = true;')
open(M,'w').write(s)
F='front/parser.cpp'; s=open(F).read()
a=s.index('// Compile server: C files follow, and more C++ files after them.'); b=s.index('void Parser::learn(void* self'); s=s[:a]+s[b:]
a=s.index('    if (server_stage_ == 0) {'); b=s.index('    Vec<Token> t;\n    if (!parse_setup.more(parse_setup.more_arg, t)) {')
s=s[:a]+'''    if (!fork_mark_) {
        stamp("server: files analysed");
        if (lazy_all_) settle_bodies();
        reopen_group();
        if (lazy_all_) settle_bodies();
        stamp("server: ready");
        fork_mark_ = arena().mark();
        parse_setup.serve(parse_setup.more_arg, &Parser::learn, this);
    }
'''+s[b:]
open(F,'w').write(s)
I='front/parser_impl.h'
sub(I,'    void end_cxx_group(const Vec<void*>& needed);\n',''); sub(I,'    int server_stage_ = 0;\n','')
P='front/parser.h'; s=open(P).read()
a=s.index('    // Compile server. scout:'); b=s.index('    // Called before the files that may change.'); s=s[:a]+s[b:]
s=s.replace('    bool (*at_tail)(void*) = nullptr;\n','').replace('Called before the files that may change.','Compile server. Called before the files that may change.'); open(P,'w').write(s)
