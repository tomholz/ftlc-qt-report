exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/parser_impl.h'
sub(f,'''    void note_trees();
''','''    void note_trees();
    usize fork_pos_ = 0;        // position in the tokens at the fork
    Vec<Func*> active_;
    const Vec<Func*>& active_funcs();
''')
f='front/parser.cpp'
sub(f,'''void Parser::note_trees() {
''','''// The functions the passes over the whole program can do something with. In a copy of the compile server these are few: not the
// ones that are whole, nor the ones that were only declared. Looked for with all threads (there are millions of functions).
const Vec<Func*>& Parser::active_funcs() {
    if (!kept.on) return prog_.funcs;
    const u32 co_destroy = interner().intern("__ftl_co_destroy"), main = interner().intern("main");
    const Vec<Func*>& all = prog_.funcs;
    Vec<Vec<Func*>> found(all.size() / 4096 + 1);
    parallel_runs(found.size(), 1, all.size() * 100, [&](usize, usize begin, usize end) {
        for (usize part = begin; part < end; ++part)
            for (usize k = part * 4096; k < min(all.size(), part * 4096 + 4096); ++k) {
                Func* f = all[k];
                const bool take = f->link || f->name == main || f->name == co_destroy
                    || (f->body ? !f->kept_at || !kept.trees[f->kept_at - 1].settled || !kept.whole(f)
                                : !f->runtime && !f->cls && f->referenced);
                if (take) found[part].push_back(f);
            }
    });
    active_.clear();
    for (const Vec<Func*>& v : found) active_.insert(active_.end(), v.begin(), v.end());
    return active_;
}

void Parser::note_trees() {
''')
s=open(f).read()
a='''    for (Func* f : prog_.funcs)
        if (!f->body && !f->runtime && !f->link && f->referenced && !f->cls
'''
assert s.count(a)==1; s=s.replace(a,'''    for (Func* f : kept.on ? Vec<Func*>(active_funcs()) : prog_.funcs)
        if (!f->body && !f->runtime && !f->link && f->referenced && !f->cls
''')
a='''        for (Func* f : prog_.funcs)
            if (f->link && f->body) {'''
assert s.count(a)==1; s=s.replace(a,'''        for (Func* f : active_funcs())
            if (f->link && f->body) {''')
a='''    for (Func* f : prog_.funcs)
        if (!f->runtime && f->body && interner().name(f->name) == "main") prog_.main = f;
'''
assert s.count(a)==2; s=s.replace(a,'''    for (Func* f : kept.on ? active_ : prog_.funcs)
        if (!f->runtime && f->body && interner().name(f->name) == "main") prog_.main = f;
''')
a='''        stamp("server: ready");
        fork_mark_'''
assert s.count(a)==1; s=s.replace(a,'''        stamp("server: ready");
        fork_pos_ = pos_;
        fork_mark_''')
open(f,'w').write(s)
f='front/sema_exceptions.cpp'
s=open(f).read()
a='''        prog_.has_handlers = true;
        for (Func* f : prog_.funcs)
'''
assert s.count(a)==1; s=s.replace(a,'''        prog_.has_handlers = true;
        for (Func* f : active_funcs())
''')
i=s.index('void Parser::spread_exceptions(const ThrowFilter')
h,t=s[:i],s[i:]
t=t.replace('{\n','{\n    const Vec<Func*>& funcs = kept.on && !settle && !kept.verify ? active_ : prog_.funcs;\n',1)
assert t.count('for (Func* f : prog_.funcs)')==4, t.count('for (Func* f : prog_.funcs)')
t=t.replace('for (Func* f : prog_.funcs)','for (Func* f : funcs)')
open(f,'w').write(h+t)
