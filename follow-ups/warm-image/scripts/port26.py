exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/sema_exceptions.cpp'
sub(f,'''    Vec<Expr*> none;
    spread_exceptions({}, none, true);
''','''    Vec<Expr*> none;
    Vec<Func*> strict;
    for (Func* f : prog_.funcs)
        if (f->strict_noexcept) strict.push_back(f);
    spread_exceptions({}, none, true);
    for (Func* f : strict) f->strict_noexcept = true;
''')
