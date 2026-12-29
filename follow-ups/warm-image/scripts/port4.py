exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/parser_impl.h','toks_.resize(toks_.size() + parse_setup.more_room, eof);','usize at = toks_.size();\n            toks_.resize(at + parse_setup.more_room);\n            std::fill(toks_.begin() + isize(at), toks_.begin() + isize(toks_.size()), eof);')
sub('driver/main.cpp','''            u.src = owned.empty() ? String(body) : std::move(owned);
        }''','''            u.src = owned.empty() ? String(body) : std::move(owned);
        }
        u.scan = scan_text(u.src, false);''')
sub('driver/main.cpp','isa_predefs(pragma_target_isa(u.src, u.isa))','isa_predefs(pragma_target_isa(u.src, u.isa, u.scan.pragmas))')
