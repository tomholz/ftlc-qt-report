exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='ir/inline.cpp'
sub(f,'''        if (g->alias && !g->alias->reachable) g->alias->reachable = true, work.push_back(g->alias);
        work.push_back(g);''','''        work.push_back(g);''')
sub(f,'''    auto visit = [&](Function* g) {
        if (g->reachable) return;
''','''    auto visit = [&](Function* g) {
        if (g->alias && !g->alias->reachable) g->alias->reachable = true, work.push_back(g->alias);
        if (g->reachable) return;
''')
