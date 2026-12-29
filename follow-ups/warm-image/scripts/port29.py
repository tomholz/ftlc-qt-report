exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
import re
sub('front/ast.h','''    bool may_throw = false, exc_checks = false;
''','''    bool may_throw = false, exc_checks = false;
    u32 kept_at = 0;  // compile server: 1 + the function's place in Kept::trees
''')
s=open('front/ast.h').read(); s=re.sub(r'(static_assert\(sizeof\(void\*\) != 8 \|\| sizeof\(Func\)) == 264\)',r'\1 <= 272)',s); open('front/ast.h','w').write(s)
f='ir/kept.h'
sub(f,'''        bool settled = false;  // its exception flags are final
''','''        bool settled = false;  // its exception flags are final
        StringView code;       // its kept code, if any
''')
sub(f,'''    UnorderedMap<const Func*, Tree> trees;
''','''    Vec<Tree> trees;
    usize coded = 0;       // functions with code
    // Which thrown types which catch clauses take, for the first `caught_types` types: `code` as __ftl_exc_isa gives it (0: 1).
    struct Caught {
        u32 a, b;
        i64 code;
    };
    Vec<Caught> caught;
    usize caught_types = 0;
''')
sub(f,'''    UnorderedMap<const Func*, StringView> code;
''','')
sub(f,'''        auto it = trees.find(f);
        return it == trees.end() ? nullptr : &it->second;
''','''        return f->kept_at ? &trees[f->kept_at - 1] : nullptr;
''')
sub(f,'''        if (verify || code.empty()) return {};
        auto it = code.find(f);
        return it == code.end() || !whole(f) ? StringView() : it->second;
''','''        const Tree* t = verify ? nullptr : tree(f);
        return !t || t->code.empty() || !whole(f) ? StringView() : t->code;
''')
f='arch/x64/codegen.cpp'
s=open(f).read()
s=s.replace('if (auto it = kept.code.find(static_cast<const Func*>(f.src)); it != kept.code.end()) {','if (const Kept::Tree* it = kept.tree(static_cast<const Func*>(f.src)); it && !it->code.empty()) {')
i=s.index('if (const Kept::Tree* it'); j=s.index('continue;',i); s=s[:i]+s[i:j].replace('it->second','it->code')+s[j:]
open(f,'w').write(s)
f='driver/main.cpp'
sub(f,'''            Ftl::kept.code[f] = in.substr(0, n);
''','''            StringView& code = Ftl::kept.trees[f->kept_at - 1].code;
            Ftl::kept.coded += code.empty();
            code = in.substr(0, n);
''')
s=open(f).read(); s=s.replace('kept.code.size()','kept.coded'); open(f,'w').write(s)
f='front/parser.cpp'
s=open(f).read()
i=s.index('    auto before = exchange(kept.trees, {});'); j=s.index('    auto open = [&](Func* f, u8 how) {',i); k=s.index('    };',j)+7
s=s[:i]+'''    usize out = 0;
    auto note = [&](Func* f, u8 how) {
        usize items = f->body->clist().size();
        if (!f->kept_at) kept.trees.push_back({f->body, items, how}), f->kept_at = u32(kept.trees.size());
        Kept::Tree& t = kept.trees[f->kept_at - 1];
        if (!t.code.empty() && (t.body != f->body || t.items != items)) t.code = {}, --kept.coded, ++out;
        t.body = f->body, t.items = items, t.open = how;
    };
    for (Func* f : prog_.funcs)
        if (f->body) note(f, u8(f->dispatcher || f->dispatch_of()));
    auto open = [&](Func* f, u8 how) {
        if (f && f->body) note(f, how);
    };
'''+s[k:]
i=s.index('    usize out = 0;\n    std::erase_if(kept.code'); j=s.index('    settle_exceptions();',i)
s=s[:i]+s[j:]
open(f,'w').write(s)
f='front/parser_impl.h'
sub(f,'''    void settle_exceptions();
''','''    void settle_exceptions();
    bool exc_catches(Type* thrown, Type* caught);
    void note_caught();
''')
f='front/sema_exceptions.cpp'
s=open(f).read()
i=s.index('    auto fnptr_conv = [&]'); j=s.index('    SrcLoc loc{};',i); helpers=s[i:j]
k=s.index('    for (usize a = 0; a < exc_types_.size(); ++a)\n        for (usize b = 0',j); l=s.index('    for (auto& [term, code] : offset_terms)',k)
s=s[:i]+s[j:k]+'''    stamp("   exc: first part");
    note_caught();
    stamp("   exc: which type a clause takes");
    for (auto [a, b, code] : kept.caught) {
        Expr* term = bin(ExprKind::LogAnd, int_type, bin(ExprKind::Eq, int_type, var_ref(tv, loc), int_lit(i64(a) + 1, int_type)),
                         bin(ExprKind::Eq, int_type, var_ref(cv, loc), int_lit(i64(b) + 1, int_type)));
        if (!code) r = bin(ExprKind::LogOr, int_type, r, term);
        else offset_terms.push_back({term, code});
    }
'''+s[l:]
s=s.replace('any_of(caught_types_, [&](int c) { return catches(a, usize(c) - 1); })','any_of(caught_types_, [&](int c) { return usize(c) - 1 == a || exc_catches(exc_types_[a], exc_types_[usize(c) - 1]); })')
h=helpers.split('    auto catches = [&](usize a, usize b) {')
body=h[1].replace('        Type* ta = exc_types_[a];\n        Type* tb = exc_types_[b];\n','').replace('        return a == b\n            || (tb','        return (tb')
new='''bool Parser::exc_catches(Type* ta, Type* tb) {
'''+h[0]+'\n'.join(x[4:] if x.startswith('        ') else x for x in body.split('\n')).rstrip()
assert new.endswith('};'); new=new[:-2].rstrip()+'''
}

// The answers for the types known so far; the copies of a compile server only add those of their own types.
void Parser::note_caught() {
    for (usize a = 0; a < exc_types_.size(); ++a)
        for (usize b = a < kept.caught_types ? kept.caught_types : 0; b < exc_types_.size(); ++b) {
            Type *ta = exc_types_[a], *tb = exc_types_[b];
            if (a != b && !exc_catches(ta, tb)) continue;
            u32 off = 0;
            if (a != b && tb->is_struct() && !is_base_of(tb, ta, &off)) off = 0;
            bool via_vbase = false;
            if (a != b && class_ptr_catch(ta, tb)) {
                if (!is_base_of(tb->base, ta->base, &off)) off = 0;
                if (ta->base->is_struct())
                    for (const VBase& v : ta->base->sd->vbases)
                        if (v.ty->sd == tb->base->sd) off = v.ptr_offset, via_vbase = true;
            }
            kept.caught.push_back({u32(a), u32(b), via_vbase ? -1 - i64(off) : off ? i64(off) + 1 : 0});
        }
    kept.caught_types = exc_types_.size();
}

'''
i=s.index('void Parser::finish_exceptions() {'); s=s[:i]+new+s[i:]
s=s.replace('for (auto& [f, t] : kept.trees) t.settled = !kept.open(f);','''for (Func* f : prog_.funcs)
        if (f->kept_at) kept.trees[f->kept_at - 1].settled = !kept.open(f);
    note_caught();''')
open(f,'w').write(s)
