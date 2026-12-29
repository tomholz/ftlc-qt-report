exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
# a part compiled ahead may lack __ftl_clone although the program has threads: thread-local variables stay thread-local
sub('ir/ir.h','''    Vec<Function*> layout''','''    bool parts_unknown = false;  // compile server: code of this module is used in other programs
    Vec<Function*> layout''')
sub('backend/backend.h','if (target_os_unix && none_of(m.funcs,','if (target_os_unix && !m.parts_unknown && none_of(m.funcs,')
sub('ir/lower.cpp','''        mod.globals.reserve(prog.globals.size());
''','''        mod.globals.reserve(prog.globals.size());
        mod.parts_unknown = kept.on;
''')
