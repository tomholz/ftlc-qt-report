exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('ir/lower.cpp','''        std::swap(full->fnptr_table, irf->fnptr_table);
''','''        std::swap(full->fnptr_table, irf->fnptr_table), std::swap(full->local_consts, irf->local_consts);
''')
