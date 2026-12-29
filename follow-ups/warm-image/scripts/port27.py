exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('ir/kept.h','''    bool verify = false;''','''    // Set in the server and its copies: functions take the form that holds in every program ("are there threads?": yes).
    bool general = std::getenv("FTLC_SERVE") && std::getenv("FTLC_KEEP") && *std::getenv("FTLC_KEEP") != '0';
    bool verify = false;''')
f='front/parse_stmts.cpp'
sub(f,'''            ld_used_seen_ = thr_used_seen_ = hard_off_seen_ = false;
            wr_seen_ = nullptr;
            if (ld_gate)''','''            ld_used_seen_ = thr_used_seen_ = hard_off_seen_ = false;
            wr_seen_ = nullptr;
            if (kept.general) ld_gate = thr_gate = false, wr_gate = nullptr;
            if (ld_gate)''')
sub('front/parser_impl.h','    int thr_known_ = -1;','    int thr_known_ = kept.general ? 1 : -1;')
sub('front/sema_arith_ext.cpp','            thr_known_ = threads;','            if (!kept.general) thr_known_ = threads;')
sub('front/sema_exceptions.cpp','''                    changed += !kept.whole(f);
''','''                    if (!kept.whole(f) && ++changed < 20)
                        std::fprintf(stderr, "SERVER: changed: %s\\n", String(interner().name(f->name)).c_str());
''')
s=open('front/parser_impl.h').read(); i=s.index('#include "'); open('front/parser_impl.h','w').write(s[:i]+'#include "ir/kept.h"\n'+s[i:])
