#!/usr/bin/env python3
# resolve_speed.py: settles the conflicts that merge_speed.sh leaves in work/everything (the speed parts of the 0.5.6
# everything tree on the 0.5.7 baseline). Each conflict block is named by a text it contains.
import re,os,sys
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/'; E=W+'everything/src/'
BLOCK=re.compile(r"<<<<<<< 0\.5\.7-baseline\n(.*?)\|\|\|\|\|\|\| 0\.5\.6-baseline\n(.*?)=======\n(.*?)>>>>>>> ours\n",re.S)
def settle(path,rules):
    s=open(E+path).read(); used=set()
    def one(m):
        up,base,ours=m[1],m[2],m[3]
        for key,fn in rules.items():
            if key in m[0]: used.add(key); return fn(up,base,ours)
        raise SystemExit(f'{path}: no rule for\n{m[0][:300]}')
    s,n=BLOCK.subn(one,s); assert used==set(rules),(path,set(rules)-used); assert '<<<<<<<' not in s
    open(E+path,'w').write(s); print(path,n,'blocks')
UP=lambda up,base,ours:up
# rt: 0.5.7 has the same idea itself
settle('rt/prelude/array_optional.hpp',{'__ftl_nth_leaf':UP})
# 0.5.7 keeps a dispatcher's cases itself (our FTLC_X_ARMS for virtual dispatchers) and builds the cast dispatcher with the last file (our FTLC_LATE_WIDE)
settle('front/sema_classes.cpp',{'VirtualArms& arms = virtual_arms_[d];':UP,'VirtualArm& arm = arms.of[c->sd];':UP})
settle('front/sema_funcptr.cpp',{'changed |= build_fp_wide();':UP})
settle('front/sema_overload.cpp',{
 'note_fn_place(name, loc)':lambda up,b,o:up.replace("tu_main_lines_ && f->body && !in_runtime())","tu_main_lines_ && (f->body || (lazy_all_ && f->lazy)) && !in_runtime())"),
 'narrow_by_class(it->second, args, near)':lambda up,b,o:'''    static const bool fast = fast_on("FTLC_FAST_OPS");
    bool op = fast && it->first < op_sym_.size() && op_sym_[it->first] == 2 && args.size() <= 2;
    Vec<Func*> some, near;
    if (op) op_deleted(it->first, it->second, args, some);
    bool narrow = !op && it->second.size() >= 16 && narrow_by_class(it->second, args, near);
    for (Func* d : op ? some : narrow ? near : it->second)
''',
 'narrow_by_class(it->second, operands, near)':lambda up,b,o:'''    Vec<Func*> found, near, some;
    static const bool fast = fast_on("FTLC_FAST_OPS");
    if (fast) op_deleted(sym, it->second, operands, some);
    bool narrow = !fast && it->second.size() >= 16 && narrow_by_class(it->second, operands, near);
    for (Func* d : fast ? some : narrow ? near : it->second)
''',
})
settle('front/parser_impl.h',{
 'struct VirtualArm { Func* impl; Stmt *cs, *run; };':UP,
 'td->is_ctor && !td->guide_ret':lambda up,b,o:'''        if (!view_filter_ || !tu_main_lines_ || program_end_ || td->runtime || td->owner || td->is_class || in_open_file(td->pos)
            || in_runtime() || (pattern_lambda_ && pattern_lambda_->tmpl == td) || inst_view_
            || (td->is_ctor && !td->guide_ret))
''',
})
settle('front/preprocess.cpp',{
 'UnorderedMap<u32, Pair<u32, u32>> was;':lambda up,b,o:up+o,
 'r.was.try_emplace(sym, s, at);':lambda up,b,o:up+'        if (exact) return;\n',
 'bool shared = false;':lambda up,b,o:'''        // exact: `static inline f(params);` is only a prototype if the file also defines f, or if it is a template
        bool tmpl = false, inl = false, shared = false;
        u32 proto = 0;
        Vec<u32> declared;
        auto fresh = [&] { tmpl = inl = false, proto = 0, is_static = is_const = shared = call = ns = init = false, parens = 0, first = true; };
''',
})
# parser.cpp: our change moved the end-of-file code into new functions and git's merge cannot follow that. The file is
# merged in three parts: before end_translation_unit and from mangled_func on by git merge-file; between them
# end_translation_unit is the 0.5.7 baseline's with our calls put in, and our functions after it are taken as they are,
# with 0.5.7's table code put into leave_unit_tables.
import subprocess,tempfile
O=W+'../../v056/work/'; A='void Parser::end_translation_unit() {'; Z='Func* Parser::mangled_func(StringView s) {'
src={k:open(v+'/src/front/parser.cpp').read() for k,v in {'new':W+'baseline','base':O+'baseline','ours':O+'everything'}.items()}
def cut(t): i=t.index(A); j=t.index(Z); return t[:i],t[i:j],t[j:]
parts={k:cut(v) for k,v in src.items()}
def merge3(n):
    with tempfile.TemporaryDirectory() as d:
        for k in parts: open(f'{d}/{k}','w').write(parts[k][n])
        r=subprocess.run(['git','merge-file','-L','0.5.7-baseline','-L','0.5.6-baseline','-L','ours','--diff3',f'{d}/new',f'{d}/base',f'{d}/ours'])
        return open(f'{d}/new').read(),r.returncode
head,c1=merge3(0); tail,c2=merge3(2)
head=BLOCK.sub(lambda m:m[1] if 'sym_tu_end_) break;' in m[0] else m[0],head)   # 0.5.7 has the #1089 line itself
print('parser.cpp: conflicts before',c1,'after',c2)
def sub(t,a,c):
    assert t.count(a)==1,a[:70]; return t.replace(a,c)
f=parts['new'][1]
# what a file needs at its end: with FTLC_LAZYALL the virtual functions are made when the bodies are settled
a0=f.index('    make_virtuals(unit_member_defs_ ? 0 : poly_unit_start_);\n'); a1=f.index('    fid_unit_start_ = func_by_id_.size();\n')
loop=f[a0:a1]
f=f[:a0]+'    if (lazy_all_ && cxx()) {\n        drain_lazy();\n        unit_needs();\n    } else {\n'+''.join('    '+l+'\n' for l in loop.rstrip('\n').split('\n'))+'    }\n'+f[a1:]
# the tables of the file: in leave_unit_tables
a0=f.index('    if (group_end) {\n        for (auto& [sym, v] : header_statics_)'); a1=f.index('    for (const HdrExtern& h : tu_hdr_externs_)')
tables=f[a0:a1]
f=f[:a0]+'''    if (lazy_all_) {
        unit_views_.resize(tu_count_ + 1);
        unit_views_[tu_count_].start = tu_start_, unit_views_[tu_count_].end = pos_;
    }
    if (lazy_all_ && cxx()) {
        unit_views_[tu_count_].group = group_views_.size();
        leave_unit_tables(unit_views_[tu_count_], false);
        if (group_end) {
            // While the names of the C++ headers are still there: everything the program needs so far.
            tu_local_.clear(), tu_tags_.clear(), tu_enums_.clear();
            settle_bodies();
            group_views_.push_back({}), leave_unit_tables(group_views_.back(), true);
        }
    } else {
        UnitView none;
        leave_unit_tables(none, group_end);
    }
'''+f[a1:]
f=sub(f,'''        if (nss_[k].sym == 0) {
''','''        if (nss_[k].sym == 0) {
            if (lazy_all_) unnamed_inl_[u32(k)] = nss_[k].inl;
''')
f=sub(f,'''            nss_[k].inl = false;
''','''            nss_[k].inl = false;
            // 0.5.7: the unnamed namespace of a header is each file's own too
            if (lazy_all_ && cxx()) unit_views_[tu_count_ - 1].unnamed.push_back(u32(k));
''')
g=parts['ours'][1]; g=g[g.index('void Parser::unit_needs() {'):]
i=g.index('void Parser::leave_unit_tables(UnitView& v, bool group_end) {'); j=g.index('void Parser::add_name(const UnitView::Name& n) {')
l=g[i:j]
a0=l.index('    if (!settling_) {\n        if (group_end) header_statics_.clear();'); a1=l.index('    if (!keep) return;\n')
t=tables
t=sub(t,'''        for (auto& [sym, v] : header_statics_) erase_if(table_[sym], [&](const Entry& e) { return !e.depth && e.p == v; });
        header_statics_.clear();
''','''        if (!settling_) {
            for (auto& [sym, hs] : header_statics_) erase_if(table_[sym], [&](const Entry& e) { return !e.depth && e.p == hs; });
            header_statics_.clear();
        }
''')
t=sub(t,'''                    if (tail != &kept) *tail = f;
''','''                    if (tail != &kept) *tail = f;
                    chain_cut(sym);
''')
t=sub(t,'''    else unit_header_statics();
''','''    else if (!settling_) unit_header_statics();
''')
l=l[:a0]+t+l[a1:]
s=head+f+g[:i]+l+g[j:]+tail
k=s.find('<<<<<<<')
if k>=0: print('left in parser.cpp:\n'+s[max(0,k-200):k+2500])
open(E+'front/parser.cpp','w').write(s); print('front/parser.cpp written')
# after the merge: places where our added code meets something 0.5.7 changed, with no conflict in the text
def fix(path,a,c,n=1):
    s=open(E+path).read(); assert s.count(a)==n,(path,a[:70],s.count(a)); open(E+path,'w').write(s.replace(a,c))
# OpenRead has one more member (dep_keys)
fix('front/preprocess.cpp','open_reads.push_back({{}, {}, {}, {}, {}, n, 0, frames.size() + 1, 0, include_ctx, !kw_unknown, next_counter});',
    'open_reads.push_back({{}, {}, {}, {}, {}, {}, n, 0, frames.size() + 1, 0, include_ctx, !kw_unknown, next_counter});')
# 0.5.7: the unnamed namespace of a header is each file's own, so a read that holds one is never shared (in 0.5.6 one
# that held no state could be)
fix('front/preprocess.cpp','unnamed |= !produced || !holds_no_state(s, k + 2);','unnamed = true;')
# New with 0.5.7 (a fault of FTLC_LAZYALL found now, the same on 0.5.6): a template whose text is in a source file itself is
# only instantiated for that file, so its instances see what that file sees, as they do without the switch.
fix('front/sema_templates.cpp','''    Override inst_view(inst_view_, settling_ && in_template(f));
''','''    bool own_text = settling_ && f->lazy->pos >= tu_start_ && f->lazy->pos < tu_end_ && main_line(toks_[f->lazy->pos].loc().line) == 1;
    Override inst_view(inst_view_, settling_ && in_template(f) && !own_text);
''')
