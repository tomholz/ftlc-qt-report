exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/parser_impl.h','''    bool more_files();
''','''    bool more_files();
    void reopen_group();
''')
sub('front/parser.cpp','''bool Parser::more_files() {
    if (!parse_setup.more) return false;
''','''// Compile server: C++ files follow after the C files. The names of the C++ headers, put away when the first C file began,
// come back for good, as if that group of files had never ended.
void Parser::reopen_group() {
    if (!lazy_all_ || !unit_langs_ || group_views_.empty() || !lang_at(pos_)) return;
    UnitView v = std::move(group_views_.back());
    group_views_.pop_back();
    set_lang(true);
    header_statics_ = std::move(v.header_statics);
    open_view(v);
    // The template instances whose bodies waited are done; what is left of the group now counts as the files' own again.
    for (const UnitView::Name& n : v.names) group_local_.push_back({n.sym, n.p});
    group_tags_ = std::move(v.tags);
}

bool Parser::more_files() {
    if (!parse_setup.more) return false;
    if (!tail_open_) {
        tail_open_ = true;
        reopen_group();
        stamp("server: C++ header names are back");
        if (lazy_all_) settle_bodies();
        stamp("server: bodies settled");
    }
''')
sub('front/parser_impl.h','''    void reopen_group();
''','''    void reopen_group();
    bool tail_open_ = false;
''')
