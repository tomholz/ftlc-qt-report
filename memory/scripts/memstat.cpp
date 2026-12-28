// Reports behind FTLC_MEMSTAT: totals per stage, and one walk over everything alive at the end of lowering.
#include "front/parser_impl.h"
#include "ir/lower.h"
namespace Ftl::MemStat {
namespace {
f64 mb(usize b) { return f64(b) / 1048576; }
String type_of(const char* pretty) {
    StringView s(pretty);
    usize a = s.find("T = "); if (a == StringView::npos) return String(s);
    s = s.substr(a + 4); usize e = s.find(']'); return String(s.substr(0, e == StringView::npos ? s.size() : e));
}
// what ftlc's own malloc uses for a request (rt/runtime/malloc.c): 16-byte classes to 1024, then 4 steps per doubling plus a 16-byte header
usize heap(usize n) {
    if (!n) return 0;
    if (n <= 1024) return (n + 15) & ~usize(15);
    if (n > 1048576) return (n + 16 + 4095) & ~usize(4095);
    int b = 63 - __builtin_clzll(n - 1);
    usize sub = ((n - 1) >> (b - 2)) & 3;
    return ((4 + sub + 1) << (b - 2)) + 16;
}
template <class T> usize vb(const Vec<T>& v) { return heap(v.capacity() * sizeof(T)); }
struct Bits {
    UnorderedMap<usize, u64*> chunk; usize last = 0; u64* lastp = nullptr;
    bool add(const void* p) {  // true the first time
        usize a = usize(p), c = a >> 21;
        if (c != last) {
            u64*& m = chunk[c];
            if (!m) m = static_cast<u64*>(std::calloc(4096, 8));
            last = c, lastp = m;
        }
        usize bit = (a & 0x1fffff) >> 3; u64& w = lastp[bit >> 6], v = u64{1} << (bit & 63);
        if (w & v) return false;
        w |= v; return true;
    }
    bool has(const void* p) const {
        auto it = chunk.find(usize(p) >> 21); if (it == chunk.end()) return false;
        usize bit = (usize(p) & 0x1fffff) >> 3; return it->second[bit >> 6] >> (bit & 63) & 1;
    }
    ~Bits() { for (auto& [k, m] : chunk) std::free(m); }
};
enum Cat { Used, UsedDispatch, UnusedInst, UnusedPlain, UnusedLib, UnusedDispatch, InInit, CatN };
const char* cat_name[] = {"lowered, ordinary", "lowered, generated dispatch", "not lowered, template instance", "not lowered, ordinary",
                          "not lowered, ftlc library", "not lowered, dispatch", "field initialisers"};
struct Own { usize funcs = 0, expr = 0, stmt = 0, lists = 0, list_heap = 0, var = 0, var_heap = 0, func_heap = 0; };
struct Walker {
    Bits seen, needed; Own own[CatN]; Cat cat = Used; usize again = 0, kind_n[64] = {}, ptrs[6] = {}, leaf_n = 0; bool types = false;
    usize args_n = 0, args_cap = 0;
    void type(const Type* t) {
        if (!t || !needed.add(t)) return;
        type(t->base), type(t->mem_of);
        for (Type* p : t->params) type(p);
        if (StructDef* sd = t->sd; sd && needed.add(sd)) {
            for (const Field& f : sd->fields) type(f.ty);
            for (const BaseSpec& b : sd->bases) type(b.ty);
            for (const VBase& b : sd->vbases) type(b.ty);
        }
    }
    void var(const Var* v) {
        if (!v) return;
        if (types) type(v->ty);
        if (!seen.add(v)) return;
        own[cat].var++, own[cat].var_heap += vb(v->data) + vb(v->relocs);
    }
    void expr(const Expr* e) {
        for (; e;) {
            if (!seen.add(e)) { again++; return; }
            Own& o = own[cat]; o.expr++; kind_n[int(e->kind)]++;
            if (types) type(e->ty);
            bool has = Expr::has_args(e->kind) && e->list;
            ptrs[(e->a != nullptr) + (e->b != nullptr) + (e->c != nullptr) + (e->var != nullptr) + (e->ival != 0)]++;
            leaf_n += !e->a && !e->b && !e->c;
            if (e->kind == ExprKind::Var) var(e->var);
            if (has) {
                o.lists++, o.list_heap += vb(*e->list), args_n += e->list->size(), args_cap += e->list->capacity();
                for (const Expr* x : *e->list) expr(x);
            }
            stmt(e->body_stmt());
            expr(e->third()), expr(e->b);
            e = e->a;
        }
    }
    void stmt(const Stmt* s) {
        if (!s) return;
        if (!seen.add(s)) { again++; return; }
        Own& o = own[cat]; o.stmt++;
        if (s->kind == StmtKind::Decl) var(s->var);
        expr(s->expr), expr(s->step_expr()), stmt(s->init), stmt(s->body), stmt(s->else_stmt());
        if (s->items) {
            o.lists++, o.list_heap += vb(*s->items);
            for (const Stmt* x : *s->items) stmt(x);
        }
    }
    void func(const Func* f) {
        Own& o = own[cat]; o.funcs++;
        if (types) type(f->ty);
        for (const Var* v : f->locals) var(v);
        for (const Var* v : f->params) var(v);
        stmt(f->body);
    }
};
usize func_heap(const Func* f) {
    return vb(f->fp_table) + vb(f->params) + vb(f->locals) + vb(f->pack_syms) + vb(f->defaults) + vb(f->label_addrs);
}
usize sd_heap(const StructDef* s) {
    return vb(s->inherit_more) + vb(s->using_members) + vb(s->unsat_names) + vb(s->using_from) + vb(s->local_statics) + vb(s->local_names)
        + vb(s->local_usings) + vb(s->local_lib_usings) + vb(s->fields) + vb(s->unnamed_bits) + vb(s->field_index) + vb(s->methods.vec) + vb(s->bases)
        + vb(s->vbases) + vb(s->statics) + vb(s->nested) + vb(s->nonpub) + vb(s->nested_templates) + vb(s->enumerators) + vb(s->bindings)
        + vb(s->primary_args) + vb(s->member_templates) + vb(s->vtable) + (s->key_text.capacity() > 15 ? heap(s->key_text.capacity() + 1) : 0);
}
struct Row { usize n = 0, heap = 0; };
template <class T> void rows(const char* what, const Row* r, const char* const* names, int k) {
    for (int i = 0; i < k; ++i)
        if (r[i].n) std::fprintf(stderr, "OBJ %-10s %-52s %9zu  %8.1f MB  + vectors %7.1f MB\n", what, names[i], r[i].n, mb(r[i].n * sizeof(T)), mb(r[i].heap));
}
}
void stage(const char* what) {
    long a = 0, b = 0;
    if (FILE* f = std::fopen("/proc/self/statm", "r")) std::fscanf(f, "%ld %ld", &a, &b), std::fclose(f);
    std::fprintf(stderr, "STAGE %s: process %.0f MB; arena asked %.1f MB (instructions %.1f, blocks %.1f, name text %.1f); tree arena %.1f MB in chunks: "
                 "expressions %zu = %.1f, statements %zu = %.1f, list headers %zu = %.1f, other %.1f\n", what, b / 256.0, mb(arena_all), mb(arena_inst), mb(arena_block),
                 mb(arena_text), mb(ast_arena.chunks.size() * arena_chunk_size), ast_n[0], mb(ast_b[0]), ast_n[1], mb(ast_b[1]), ast_n[2], mb(ast_b[2]), mb(ast_b[3]));
    Vec<Kind*> ks;
    for (Kind* k = kinds; k; k = k->next) ks.push_back(k);
    std::ranges::sort(ks, [](Kind* x, Kind* y) { return x->n * x->size > y->n * y->size; });
    for (Kind* k : ks)
        if (k->n * k->size > (1 << 20)) std::fprintf(stderr, "ARENA %-40s %9zu x %5zu = %8.1f MB\n", type_of(k->name).c_str(), k->n, k->size, mb(k->n * k->size));
#ifdef FTLC_HEAPTAG
    Vec<HeapRec*> hs; long live = 0;
    for (HeapRec* h = heap_recs; h; h = h->next) hs.push_back(h), live += h->live;
    std::ranges::sort(hs, [](HeapRec* x, HeapRec* y) { return x->live > y->live; });
    std::fprintf(stderr, "HEAP live in containers %.1f MB\n", mb(usize(live)));
    for (usize k = 0; k < hs.size() && k < 70 && hs[k]->live > (2 << 20); ++k) std::fprintf(stderr, "HEAP %8.1f MB  %s\n", mb(usize(hs[k]->live)), type_of(hs[k]->name).substr(0, 220).c_str());
#endif
}
void lex_report(const LexResult& lx) {
    sizeof_var = sizeof(Var), sizeof_type = sizeof(Type), sizeof_func = sizeof(Func);
    usize s = 0;
    for (const String& x : lx.strings) s += x.capacity() > 15 ? heap(x.capacity() + 1) : 0;
    std::fprintf(stderr, "LEX tokens %zu (capacity %zu) x %zu = %.1f MB (capacity %.1f MB); strings %zu = %.1f MB + text %.1f MB; macro_at %.1f MB; line_marks %.1f MB; "
                 "raw tokens %zu; spliced text %.1f MB; interner names %zu\n", lx.tokens.size(), lx.tokens.capacity(), sizeof(Token), mb(lx.tokens.size() * sizeof(Token)),
                 mb(lx.tokens.capacity() * sizeof(Token)), lx.strings.size(), mb(vb(lx.strings)), mb(s), mb(vb(lx.macro_at)), mb(vb(lx.line_marks)), lx.user_raw_n,
                 mb(lx.spliced.capacity()), interner().size());
}
void walk(const Program& prog, const IR::Module& mod) {
    if (std::getenv("FTLC_MEM_LOWER")) return;  // the trees are gone
    Walker w;
    auto lowered = [](const Func* f) { return f->lower_node && f->body; };
    auto dispatch = [](const Func* f) { return f->dispatcher || f->fp_thunk || f->dispatch_of; };
    auto inst = [](const Func* f) { return f->tmpl_inst || f->inst_of || (f->cls && f->cls->sd && f->cls->sd->tmpl); };
    const Ptrs& fs = Of<Func>::all;
    for (int pass = 0; pass < 2; ++pass)
        for (usize k = 0; k < fs.n; ++k) {
            const Func* f = static_cast<const Func*>(fs.at[k]);
            if (lowered(f) != (pass == 0) || !f->body) continue;
            w.types = pass == 0;
            w.cat = pass == 0 ? (dispatch(f) ? UsedDispatch : Used) : dispatch(f) ? UnusedDispatch : f->runtime ? UnusedLib : inst(f) ? UnusedInst : UnusedPlain;
            w.func(f);
        }
    w.types = false, w.cat = InInit;
    const Ptrs& sds = Of<StructDef>::all;
    for (usize k = 0; k < sds.n; ++k) for (const Field& f : static_cast<const StructDef*>(sds.at[k])->fields) w.expr(f.init);
    usize te = 0, ts = 0, tl = 0, th = 0;
    for (int c = 0; c < CatN; ++c) {
        const Own& o = w.own[c]; te += o.expr, ts += o.stmt, tl += o.lists, th += o.list_heap;
        std::fprintf(stderr, "TREE %-32s functions %8zu  expressions %9zu statements %9zu = %8.1f MB  lists %8.1f MB (heap %7.1f)  variables %8zu = %7.1f MB (heap %6.1f)\n",
                     cat_name[c], o.funcs, o.expr, o.stmt, mb(o.expr * 64 + o.stmt * 56), mb(o.lists * 24 + o.list_heap), mb(o.list_heap), o.var, mb(o.var * sizeof(Var)), mb(o.var_heap));
    }
    std::fprintf(stderr, "TREE reached from no function or field: expressions %zu statements %zu list headers %zu = %.1f MB (heap of their lists not measured)\n", ast_n[0] - te, ast_n[1] - ts,
                 ast_n[2] - tl, mb((ast_n[0] - te) * 64 + (ast_n[1] - ts) * 56 + (ast_n[2] - tl) * 24));
    std::fprintf(stderr, "TREE nodes met again (shared) %zu; argument slots %zu used of %zu\n", w.again, w.args_n, w.args_cap);
    std::fprintf(stderr, "EXPR of the 5 words (value, a, b, c, var) in use: 0:%zu 1:%zu 2:%zu 3:%zu 4:%zu 5:%zu; without children %zu\nEXPR by kind:", w.ptrs[0], w.ptrs[1], w.ptrs[2], w.ptrs[3], w.ptrs[4], w.ptrs[5], w.leaf_n);
    static const char* const kn[] = {"Int","Float","Str","Var","FuncRef","Neg","BitNot","LogNot","Deref","AddrOf","Add","Sub","Mul","Div","Rem","Shl","Shr","BitAnd","BitOr","BitXor","Eq","Ne","Lt","Le","Gt","Ge","LogAnd","LogOr","Assign","Cond","Call","Cast","Comma","Member","PreInc","PostInc","Syscall","Sqrt","Fma","FRound","InitList","Desig","StmtExpr","Ovf"};
    for (int k = 0; k < 44; ++k) if (w.kind_n[k] * 200 > te) std::fprintf(stderr, " %s %zu", kn[k], w.kind_n[k]);
    std::fputc('\n', stderr);
    for (usize k = 0; k < n_samples; ++k) {
        if (!samples[k].n) continue;
        std::fprintf(stderr, "SAMPLE %d", int(what == '4' ? w.needed.has(reinterpret_cast<void*>(samples[k].at)) : what == '5' ? reinterpret_cast<const Func*>(samples[k].at)->body != nullptr : w.seen.has(reinterpret_cast<void*>(samples[k].at))));
        for (int i = 0; i < samples[k].n; ++i) std::fprintf(stderr, " %zx", usize(samples[k].pc[i]));
        std::fputc('\n', stderr);
    }
    // functions
    static const char* const fn[] = {"lowered", "body analysed, not lowered: template instance", "body analysed, not lowered: other", "no body, referenced by lowered code",
        "body never analysed: member of template instance", "body never analysed: other", "declaration only: member of template instance", "declaration only: other"};
    Row fr[8]; usize implicit = 0;
    for (usize k = 0; k < fs.n; ++k) {
        const Func* f = static_cast<const Func*>(fs.at[k]);
        int c = lowered(f) ? 0 : f->body ? (inst(f) ? 1 : 2) : f->lower_node ? 3 : f->lazy ? (inst(f) ? 4 : 5) : inst(f) ? 6 : 7;
        fr[c].n++, fr[c].heap += func_heap(f), implicit += f->implicit;
    }
    rows<Func>("Func", fr, fn, 8);
    std::fprintf(stderr, "OBJ Func implicit members %zu; in program list %zu; IR functions kept %zu\n", implicit, prog.funcs.size(), mod.funcs.size());
    // variables
    static const char* const vn[] = {"locals and parameters of lowered functions", "locals and parameters of bodies not lowered", "globals", "waiting in a delayed body record", "parameters listed by a function without a body", "referred to by none of these"};
    Row vr[6]; const Ptrs& vs = Of<Var>::all;
    Bits lw, un, lz, nb;
    const Ptrs& lbs = Of<LazyBody>::all;
    for (usize k = 0; k < lbs.n; ++k) for (const Var* v : static_cast<const LazyBody*>(lbs.at[k])->params) if (v) lz.add(v);
    for (usize k = 0; k < fs.n; ++k) {
        const Func* f = static_cast<const Func*>(fs.at[k]);
        Bits& b = !f->body ? nb : lowered(f) ? lw : un;
        for (const Var* v : f->locals) b.add(v);
        for (const Var* v : f->params) b.add(v);
    }
    for (usize k = 0; k < vs.n; ++k) {
        const Var* v = static_cast<const Var*>(vs.at[k]); int c = lw.has(v) ? 0 : un.has(v) ? 1 : v->global ? 2 : lz.has(v) ? 3 : nb.has(v) ? 4 : 5;
        vr[c].n++, vr[c].heap += vb(v->data) + vb(v->relocs);
    }
    rows<Var>("Var", vr, vn, 6);
    // classes
    static const char* const sn[] = {"template instance, layout reached from lowered code", "template instance, complete, not reached", "template instance, named only (never completed)",
        "ordinary class, reached", "ordinary class, not reached", "closure, reached", "closure, not reached"};
    Row sr[7]; usize no_def = 0;
    for (usize k = 0; k < sds.n; ++k) {
        const StructDef* s = static_cast<const StructDef*>(sds.at[k]); bool need = w.needed.has(s);
        int c = s->is_closure ? (need ? 5 : 6) : s->tmpl ? (need ? 0 : s->complete ? 1 : 2) : need ? 3 : 4;
        sr[c].n++, sr[c].heap += sd_heap(s), no_def += s->tmpl && !s->complete && !s->lazy;
    }
    rows<StructDef>("StructDef", sr, sn, 7);
    static const char* const lazy_n[] = {"instance not complete, marked lazy", "instance not complete, not lazy"};
    Row lr[2]; for (usize k = 0; k < sds.n; ++k) { const StructDef* s = static_cast<const StructDef*>(sds.at[k]); if (s->tmpl && !s->complete && !s->is_closure) lr[!s->lazy].n++; }
    rows<StructDef>("(detail)", lr, lazy_n, 2);
    // types
    static const char* const tn[] = {"reached from lowered code", "class", "pointer", "reference", "function", "array", "dependent or parameter", "scalar and enum"};
    Row tr[8]; const Ptrs& ts2 = Of<Type>::all;
    for (usize k = 0; k < ts2.n; ++k) {
        const Type* t = static_cast<const Type*>(ts2.at[k]);
        int c = w.needed.has(t) ? 0 : t->kind == TypeKind::Struct ? 1 : t->kind == TypeKind::Ptr ? 2 : t->kind == TypeKind::Ref ? 3 : t->kind == TypeKind::Func ? 4 : t->kind == TypeKind::Array ? 5
            : t->kind == TypeKind::TParam || t->kind == TypeKind::Dep ? 6 : 7;
        tr[c].n++, tr[c].heap += vb(t->params);
    }
    rows<Type>("Type", tr, tn, 8);
    Row lb[1]; const Ptrs& ls = Of<LazyBody>::all;
    for (usize k = 0; k < ls.n; ++k) { const LazyBody* b = static_cast<const LazyBody*>(ls.at[k]); lb[0].n++, lb[0].heap += vb(b->params) + vb(b->bindings); }
    static const char* const lbn[] = {"delayed body records"}; rows<LazyBody>("LazyBody", lb, lbn, 1);
    // IR
    usize insts = 0, blocks = 0, ih = 0, dead = 0, other = 0, gd = 0;
    for (const IR::Function* f : mod.funcs) {
        blocks += f->blocks.size(), other += vb(f->blocks) + sizeof(IR::Function) + vb(f->switches) + vb(f->switch_cases) + vb(f->fnptr_table) + vb(f->params);
        for (const IR::Block* b : f->blocks) { insts += b->insts.size(), ih += vb(b->insts); for (const IR::Inst* i : b->insts) if (i->ops.size() > 2) other += heap(i->ops.size() * 8); }
    }
    for (const IR::Global& g : mod.globals) gd += vb(g.data) + vb(g.relocs) + sizeof g;
    static_cast<void>(dead);
    std::fprintf(stderr, "IR kept functions %zu, instructions in blocks %zu = %.1f MB, blocks %zu = %.1f MB, block vectors %.1f MB, other %.1f MB; globals %zu = %.1f MB\n", mod.funcs.size(), insts, mb(insts * 64),
                 blocks, mb(blocks * sizeof(IR::Block)), mb(ih), mb(other), mod.globals.size(), mb(gd));
    std::fprintf(stderr, "SIZES Func %zu StructDef %zu Type %zu Var %zu Field %zu TemplateDef %zu TArg %zu Block %zu IR::Function %zu Token %zu Entry %zu\n", sizeof(Func), sizeof(StructDef), sizeof(Type), sizeof(Var),
                 sizeof(Field), sizeof(TemplateDef), sizeof(TArg), sizeof(IR::Block), sizeof(IR::Function), sizeof(Token), sizeof(Entry));
}
}
