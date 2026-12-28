# apply_counts.py <src-dir> : counts how often the hot functions run and how many list entries they walk.
# Prints COUNT lines at the end of analysis when FTLC_COUNTS is set. No change in behaviour.
import sys,re
d=sys.argv[1]; levers='FTLC_FAST_OPS' in open(d+'/src/front/sema_overload.cpp').read()
names=[]
def c(n):
    if n not in names: names.append(n)
    return 'Cnt::c[%d]'%names.index(n)
def edit(f,pairs):
    p=d+'/src/front/'+f; s=open(p).read()
    for a,b,*o in pairs:
        n=s.count(a)
        if o and o[0]=='opt' and n==0: continue
        assert n==1 or (o and o[0]=='all' and n),(f,a,n); s=s.replace(a,b)
    open(p,'w').write(s)
def entry(sig,code): return (sig,sig+'\n    '+code)
q='u32 sym, Vec<Expr*> operands, SrcLoc loc, bool exact'
edit('sema_overload.cpp',[
 entry('Expr* Parser::user_operator_found(%s) {'%q,'++%s;'%c('user_operator_found: calls')),
 entry('ConvSeq Parser::conv_seq(Func* f, Type* p, Expr* a, bool is_this, bool std_only, bool strict) {','++%s;'%c('conv_seq: calls')),
 entry('void Parser::keep_operand_matches(const Vec<Func*>& cands, usize from, const Vec<Expr*>& operands, Vec<Func*>& out) {','++%s, %s += cands.size() - from;'%(c('keep_operand_matches: calls'),c('keep_operand_matches: candidates tested'))),
 ('    for (Func* d : it->second)\n        if (d->cls ? o0->is_struct()','    ++%s, %s += it->second.size();\n    for (Func* d : it->second)\n        if (d->cls ? o0->is_struct()'%(c('deleted_operator_check: calls'),c('deleted_operator_check: deleted functions tested')),'opt'),
 ('        for (Func **at = nullptr, *f = head; f; at = &f->next_overload, f = f->next_overload)\n','        ++%s;\n        for (Func **at = nullptr, *f = head; f; at = &f->next_overload, f = f->next_overload, ++%s)\n'%(c('declare_func_impl: searches of an overload chain'),c('declare_func_impl: chain entries passed over'))),
 ('        for (Func* f = td->plain; f; f = f->next_overload)\n            if (same_signature(f->ty, ty) && !cv_differs(f)) {','        ++%s;\n        for (Func* f = td->plain; f; f = f->next_overload, ++%s)\n            if (same_signature(f->ty, ty) && !cv_differs(f)) {'%(c('declare_func_impl: searches of functions beside a library template'),c('declare_func_impl: functions beside a library template passed over')),'opt'),
 ('        for (Func* f = td->plain; f; plain_last = f, f = f->next_overload) {','        ++%s;\n        for (Func* f = td->plain; f; plain_last = f, f = f->next_overload) {\n            ++%s;'%(c('declare_func_impl: searches of functions beside a library template'),c('declare_func_impl: functions beside a library template passed over')),'opt'),
 ('auto keep) {\n    usize before = cands.size();','auto keep) {\n    ++%s; for (Func* g = f; g; g = g->next_overload) ++%s;\n    usize before = cands.size();'%(c('append_chain: calls'),c('append_chain: chain entries walked'))),
]+([ ('    if (c.gen != chain_gen_) c.tail = nullptr,','    ++%s; if (c.gen != chain_gen_) ++%s;\n    if (c.gen != chain_gen_) c.tail = nullptr,'%(c('op_candidates: calls'),c('op_candidates: index thrown away and rebuilt'))),
      ('        OpRow r = op_row(f, c.n++);','        OpRow r = op_row(f, c.n++); ++%s;'%c('op_candidates: index rows made')),
      ('    for (OpRow& r : c.open)\n        if (!op_never(r, flt)) got','    %s += c.open.size();\n    for (OpRow& r : c.open)\n        if (!op_never(r, flt)) got'%c('op_candidates: index rows tested'))] if levers else []))
edit('sema_exprs.cpp',[
 ('    erase_if(exc_calls_, [&]','    ++%s, %s += exc_calls_.size();\n    erase_if(exc_calls_, [&]'%(c('scratch_release: releases'),c('scratch_release: pending calls (exc_calls_) scanned')),'opt')])
edit('sema_classes.cpp',[
 entry('void Parser::access_classes(Func* ctx, AccessClasses& out) {','++%s;'%c('access_classes: calls')),
 ('                if (!cls || friend_spec_ok(d, cls)) add(d);','                if (++%s; !cls || friend_spec_ok(d, cls)) add(d);'%c('access_classes: befriending classes tested')),
 entry('Type* Parser::class_body(Type* st, u32 name) {','++%s; if (!st->sd->tmpl) ++%s;'%(c('class_body: calls'),c('class_body: calls for a class that is not a template instance')))])
edit('sema_funcptr.cpp',[
 entry('bool Parser::build_fn_dispatchers() {','++%s, %s += fp_dispatchers_.size();'%(c('build_fn_dispatchers: calls'),c('build_fn_dispatchers: dispatchers visited'))),
 ('    for (auto& [f, ts] : fp_cast_fns_) mix_fn(f), mix(ts.size());','    %s += fp_cast_fns_.size();\n    for (auto& [f, ts] : fp_cast_fns_) mix_fn(f), mix(ts.size());'%c('build_fp_wide: cast functions hashed'),'opt'),
 ('            for (Func* f : at->second) mix_fn(f);','            for (Func* f : at->second) mix_fn(f), ++%s;'%c('build_fp_wide: address-taken functions hashed'),'opt')])
edit('parse_decls.cpp',[
 ('            for (auto* l : {&member_shadows_, &tu_local_, &group_local_})','            ++%s, %s += member_shadows_.size() + tu_local_.size() + group_local_.size();\n            for (auto* l : {&member_shadows_, &tu_local_, &group_local_})'%(c('enum_spec: unscoped enums'),c('enum_spec: shadowed-name entries scanned')))])
edit('sema_templates.cpp',[
 entry('Type* Parser::instantiate_class_new(TemplateDef* td, Vec<TArg>& args, String& key) {','++%s; ++Cnt::cls[std::string(interner().name(td->name))]; if (Cnt::seen.insert(std::to_string(reinterpret_cast<uptr>(td)) + std::string(key)).second) ++%s;'%(c('instantiate_class_new: calls'),c('instantiate_class_new: distinct template and arguments'))),
 entry('Func* Parser::instantiate_func(TemplateDef* td, const Vec<TArg>& args) {','++%s;'%c('instantiate_func: calls')),
 ('    } pattern_undo{in_pattern_, exchange(in_pattern_, false)};\n    u32 inst_depth = (fn_ ? fn_->inst_depth : 0) + 1;\n    if (inst_depth > max_inst_depth) inst_depth_exceeded("function"','    } pattern_undo{in_pattern_, exchange(in_pattern_, false)};\n    ++%s; ++Cnt::fun[std::string(interner().name(td->name))];\n    u32 inst_depth = (fn_ ? fn_->inst_depth : 0) + 1;\n    if (inst_depth > max_inst_depth) inst_depth_exceeded("function"'%c('instantiate_func: not found in the tables, signature made'))])
edit('parser.cpp',[
 entry('bool Parser::link_earlier_unit_instance(Func* f) {','++%s;'%c('link_earlier_unit_instance: calls')),
 ('            if (i == x) return String(k);','            if (++%s; i == x) return String(k);'%c('link_earlier_unit_instance: instances scanned'),'opt'),
 ('    prog_.roots.push_back(rt(HookId::rt_exit));','    Cnt::report();\n    prog_.roots.push_back(rt(HookId::rt_exit));')])
edit('preprocess.cpp',[
 ('            for (const Dep& e : d->second) note_dep(','            if (++%s; true) for (const Dep& e : d->second) if (++%s; true) note_dep('%(c('share_read: shared headers whose tests are replayed'),c('share_read: tests replayed through note_dep'))),
 ('    void note_dep(u32 sym, const String& value, u32 via = 0) {','    void note_dep(u32 sym, const String& value, u32 via = 0) {\n        ++%s;'%c('note_dep: calls')),
 ('            OpenRead& r = open_reads[k];\n            u32 o','            OpenRead& r = open_reads[k]; ++%s;\n            u32 o'%c('note_dep: open headers visited')),
 ('                if (a == r.n) return ~0u;\n','                if (++%s; a == r.n) return ~0u;\n'%c('note_dep: include parents walked')),
 ('            if (std::ranges::contains(noted, v)) return;','            %s += noted.size(); if (std::ranges::contains(noted, v)) return;'%c('note_dep: earlier values compared'))])
p=d+'/src/front/ast.h'; s=open(p).read()
s=s.replace('struct Func;\n','struct Cnt { static inline long c[64] = {}; static inline std::unordered_map<std::string, long> cls, fun; static inline std::unordered_set<std::string> seen;\n  static void report() {\n    if (!std::getenv("FTLC_COUNTS")) return;\n    static const char* n[] = {%s};\n    for (int k = 0; k < %d; ++k) std::fprintf(stderr, "COUNT %%14ld  %%s\\n", c[k], n[k]);\n    for (auto& [n, k] : cls) if (k > 500) std::fprintf(stderr, "TOPCLASS %%ld %%s\\n", k, n.c_str());\n    for (auto& [n, k] : fun) if (k > 500) std::fprintf(stderr, "TOPFUNC %%ld %%s\\n", k, n.c_str()); } };\nstruct Func;\n'%(', '.join('"%s"'%x for x in names),len(names)),1); open(p,'w').write(s)
# the preprocessor does not include ast.h: give it the same counters
p=d+'/src/front/preprocess.cpp'; s=open(p).read()
if 'front/ast.h' not in s:
    i=s.index('namespace Ftl {'); s=s[:i]+'#include "front/ast.h"\n'+s[i:]; open(p,'w').write(s)
