import sys
def sub(f,a,b,n=1):
    s=open(f).read(); assert s.count(a)==n,(f,a[:60],s.count(a)); open(f,'w').write(s.replace(a,b))
sub('front/include_expand.cpp','''    IncludeFiles& search(u32 f) {
''','''    Vec<String> targets;
    // A unit that joins after the program's files were laid out: its text is a late file.
    void add_late_unit(UnitFiles u, const String& predefs, const String& src, u32 s) {
        u32 head = u32(std::ranges::count(predefs, '\\n'));
        u.root = u32(paths.size()), u.main_line = next_line + head;
        if (!u.home.empty()) homes[u.root] = u.home;
        own_file(u.base, s);
        String& owned = *late_owned.emplace_back(std::make_unique<String>(predefs + src));
        late_files.push_back({owned, next_line});
        if (head) map.push_back({.file = "<command line>", .first = next_line, .orig_line = 1});
        map.push_back({.file = u.base, .first = next_line + head, .orig_line = 1});
        next_line += u32(std::ranges::count(owned, '\\n')) + 2;
        late_end.push_back(next_line);
        units.push_back(std::move(u));
    }
    IncludeFiles& search(u32 f) {
''')
f='front/lexer.cpp'
sub(f,'''        Preprocessor pp(in, out.tokens, out);
        if (in.size() >= 8192) {''','''        bool hold = hold_program_files && lex_options.files && !lazy_bodies;
        auto owned = std::make_unique<Preprocessor>(in, out.tokens, out);
        Preprocessor& pp = *owned;
        pp.hold = hold;
        if (in.size() >= 8192 && !hold) {''')
sub(f,'''            stable_sort(out.line_marks,
                             [](const LexResult::LineMark& a, const LexResult::LineMark& b) { return a.from < b.from; });
            auto by_line = [](const Pair<u32, u32>& a, const Pair<u32, u32>& b) { return a.first < b.first; };
            stable_sort(pf->order, by_line);
            pf->order.erase(std::unique(pf->order.begin(), pf->order.end(),
                                        [](const Pair<u32, u32>& a, const Pair<u32, u32>& b) { return a.first == b.first; }),
                            pf->order.end());
''','''            order_program_files(out, pf);
''')
f='front/parser_impl.h'
sub(f,'''        toks_.reserve(room);
        prog_end_ = toks_.size();
''','''        toks_.reserve(room + (parse_setup.more ? parse_setup.more_room : 0));
        if (parse_setup.more) {
            Token eof = toks_.back();
            toks_.resize(toks_.size() + parse_setup.more_room, eof);
        }
        prog_end_ = toks_.size();
''')
f='front/preprocess.cpp'
sub(f,'''        for (usize j = 0; j < n; ++j) moved[to[j] - strings_from] = std::move(lx.strings[strings_from + j]);
        for (usize j = 0; j < n; ++j) lx.strings[strings_from + j] = std::move(moved[j]);
''','''        // Kept macros and later units still name the strings by their old numbers: leave those, order a copy.
        if (hold) for (u32& t : to) t += u32(n);
        u32 to_base = strings_from + (hold ? u32(n) : 0);
        for (usize j = 0; j < n; ++j) moved[to[j] - to_base] = hold ? lx.strings[strings_from + j] : std::move(lx.strings[strings_from + j]);
        if (hold) lx.strings.resize(lx.strings.size() + n);
        for (usize j = 0; j < n; ++j) lx.strings[to_base + j] = std::move(moved[j]);
''')
sub(f,'''        if (marks && use_filter) note_output(dst->size(), 0);
        else marks = nullptr;
        dst->push_back(in[i]);
''','''        if (marks && use_filter) note_output(dst->size(), 0);
        else marks = nullptr;
        if (hold) push_tu_end();
        dst->push_back(in[i]);
''')
