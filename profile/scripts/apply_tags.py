# apply_tags.py <src-dir> : adds marker functions that a profiler can see in the call stack (no change in behaviour)
#   top_tag_K  around every namespace-level declaration, K = kind*8 + owner*2 + repeat
#   body_tag_K around every function body,                K = owner*2 + instance
#   inst_tag_K around every class template instantiation, K = owner
# repeat = the same file:line:column started a declaration in an earlier file of the command.
# FTLC_TAGSTAT=1 prints counts of declarations and tokens per kind/owner/repeat, and per file.
import sys,re
# apply_tags.py <src-dir> glaze : owner 1 is the glaze JSON library instead of system headers (used for the whole application)
SYS='    if (s.starts_with("/usr/") || s.starts_with("<")) return lo = 1;\n'
if sys.argv[2:]==['glaze']: SYS='    if (s.find("/glaze/") != StringView::npos) return lo = 1;\n'
d=sys.argv[1]
# separate names, because ftlc's symbol table leaves template arguments out
GEN='    volatile int tag_sink_ = 0;   // the store after the call keeps ftlc from turning it into a jump\n'
GEN+=''.join('    [[gnu::noinline]] void top_tag_%d() { top_level_impl(); tag_sink_ = 1; }\n'%k for k in range(64))
GEN+=''.join('    [[gnu::noinline]] void body_tag_%d(Func* f, Vec<Var*>& p, Type* c) { if (c) method_body_impl(f, p, c); else function_body_impl(f, p); tag_sink_ = 1; }\n'%k for k in range(8))
GEN+=''.join('    [[gnu::noinline]] void inst_tag_%d(TemplateDef* td, Type* st) { class_instance_body_impl(td, st); tag_sink_ = 1; }\n'%k for k in range(4))
GEN+='    void top_dispatch(int k) { switch (k) {'+' '.join('case %d: return top_tag_%d();'%(k,k) for k in range(64))+' } }\n'
GEN+='    void body_dispatch(int k, Func* f, Vec<Var*>& p, Type* c) { switch (k) {'+' '.join('case %d: return body_tag_%d(f, p, c);'%(k,k) for k in range(8))+' } }\n'
GEN+='    void inst_dispatch(int k, TemplateDef* td, Type* st) { switch (k) {'+' '.join('case %d: return inst_tag_%d(td, st);'%(k,k) for k in range(4))+' } }\n'
def sub(f,a,b,n=1):
    p=d+'/src/front/'+f; s=open(p).read(); assert s.count(a)>=1,(f,a); assert n==0 or s.count(a)==n,(f,a,s.count(a)); open(p,'w').write(s.replace(a,b.replace('@SYS@',SYS)))
sub('parser_impl.h','    void top_level();','''    void top_level();
    void top_level_impl();
    void function_body_impl(Func* f, Vec<Var*>& params);
    void method_body_impl(Func* f, Vec<Var*>& params, Type* cls);
    void class_instance_body_impl(TemplateDef* td, Type* st);
'''+GEN+'''
    int tag_owner(u32 line, const char** file = nullptr, u32* fl = nullptr);
    struct TagFile { long n[2] = {}, tok[2] = {}; };
    std::unordered_map<std::string, TagFile> tag_files_;
    std::unordered_map<std::string, u32> tag_seen_;
    long tag_n_[64] = {}, tag_tok_[64] = {}, tag_inner_ = 0;
    void tag_report();''')
sub('parse_decls.cpp','void Parser::top_level() {','''int Parser::tag_owner(u32 line, const char** file, u32* fl) {
    const char* f = nullptr; u32 l = 0;
    if (!line || !diag_line_file(line, &f, &l) || !f) return 3;
    if (file) *file = f, *fl = l;
    static const char* lf = nullptr; static int lo = 0;
    if (f == lf) return lo;
    StringView s(f); lf = f;
    if (s.find("3rdparty") != StringView::npos) return lo = 2;
    if (s.find("qtbase/") != StringView::npos || s.find("build-ftlc24/") != StringView::npos || s.find("ftlc-shim") != StringView::npos || s.find("qtnetworkauth/") != StringView::npos) return lo = 0;
@SYS@    return lo = 2;
}
void Parser::top_level() {
    const char* f = ""; u32 fl = 0;
    int own = pos_ < user_start_ ? 3 : tag_owner(peek().loc().line, &f, &fl), rep = 0;
    if (own != 3) {
        char key[24]; std::snprintf(key, sizeof key, ":%u:%u", fl, peek().loc().col);
        auto [it, fresh] = tag_seen_.try_emplace(std::string(f) + key, u32(tu_count_));
        rep = !fresh && it->second != u32(tu_count_);
    }
    Tok t = peek().kind;
    int kind = t == Tok::KwNamespace || (t == Tok::KwInline && peek(1).kind == Tok::KwNamespace) || (t == Tok::KwExtern && peek(1).kind == Tok::StrLit) ? 0
        : t == Tok::KwTemplate ? 1 : t == Tok::KwClass || t == Tok::KwStruct ? 2 : t == Tok::KwEnum ? 3
        : t == Tok::KwUsing || t == Tok::KwTypedef ? 4 : t == Tok::Semi ? 5 : 6;
    int k = kind * 8 + own * 2 + rep;
    usize from = pos_; long outer = std::exchange(tag_inner_, 0);
    top_dispatch(k);
    long all = pos_ > from ? long(pos_ - from) : 0, mine = all - tag_inner_;
    tag_inner_ = outer + all; ++tag_n_[k]; tag_tok_[k] += mine;
    if (own != 3) { TagFile& tf = tag_files_[f]; ++tf.n[rep]; tf.tok[rep] += mine; }
}
void Parser::tag_report() {
    if (!std::getenv("FTLC_TAGSTAT")) return;
    static const char* kn[] = {"namespace/extern block", "template", "class", "enum", "using/typedef", "empty", "function/variable/other", "-"};
    static const char* on[] = {"Qt", "std+system", "other", "ftlc library"};
    for (int k = 0; k < 64; ++k) if (tag_n_[k]) std::fprintf(stderr, "TAG %-24s %-12s %-6s decls %8ld tokens %10ld\\n", kn[k >> 3], on[k >> 1 & 3], k & 1 ? "repeat" : "first", tag_n_[k], tag_tok_[k]);
    for (auto& [f, t] : tag_files_) std::fprintf(stderr, "TAGFILE %ld %ld %ld %ld %s\\n", t.n[0], t.tok[0], t.n[1], t.tok[1], f.c_str());
}
void Parser::function_body(Func* f, Vec<Var*>& params) {
    body_dispatch((f->runtime ? 3 : tag_owner(f->loc.line)) * 2 + (f->tmpl_inst || f->inst_of), f, params, nullptr);
}
void Parser::method_body(Func* f, Vec<Var*>& params, Type* cls) {
    bool inst = f->tmpl_inst || f->inst_of;
    for (const Type* c = cls; c && c->sd && !inst; c = c->sd->outer) inst = c->sd->tmpl != nullptr;
    body_dispatch((f->runtime ? 3 : tag_owner(f->loc.line)) * 2 + inst, f, params, cls);
}
void Parser::class_instance_body(TemplateDef* td, Type* st) {
    inst_dispatch(td->pos < user_start_ ? 3 : tag_owner(toks_[td->pos].loc().line), td, st);
}
void Parser::top_level_impl() {''')
p=d+'/src/front/parse_decls.cpp'; s=open(p).read(); a='void Parser::function_body(Func* f, Vec<Var*>& params) {\n    '
i=s.rindex(a); s=s[:i]+a.replace('function_body','function_body_impl')+s[i+len(a):]; open(p,'w').write(s)
sub('sema_classes.cpp','void Parser::method_body(','void Parser::method_body_impl(')
sub('sema_templates.cpp','void Parser::class_instance_body(','void Parser::class_instance_body_impl(')
sub('parser.cpp','    prog_.roots.push_back(rt(HookId::rt_exit));','    tag_report();\n    prog_.roots.push_back(rt(HookId::rt_exit));')
