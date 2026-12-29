exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('arch/x64/codegen.cpp','''    kept.fresh.resize(m.funcs.size());
''','''    for (Function* f : m.funcs)
        for (Function*& t : f->fnptr_table)
            while (t->alias) t = t->alias;
    kept.fresh.resize(m.funcs.size());
''')
