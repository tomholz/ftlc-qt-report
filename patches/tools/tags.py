# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# Which idea each group of changed lines belongs to. Keys are <file>:<group number> from groups.py; a bare file name is the default.
ALL='FIX409 SW INDEX MEMO SIG SCR ACC LINK WIDE ARMS HDR HFR LAZY LVL M X'.split()
T={'arch/x64/codegen.cpp':'X','driver/main.cpp':'X','driver/main.cpp:10':'LVL','driver/main.cpp:15':'M','driver/main.cpp:17':'M',
'driver/main.cpp:18':'M','driver/main.cpp:19':'M',
'front/ast.h:0':'M','front/ast.h:1':'M','front/ast.h:2':'SIG',
'front/include_expand.cpp':'HDR','front/include_expand.cpp:1':'X',
'front/lexer.cpp':'X','front/lexer.h':'X','front/lexer.h:1':'HDR','front/libimage.cpp':'X',
'front/parse_decls.cpp':'X','front/parse_decls.cpp:1':'FIX409','front/parse_decls.cpp:2':'FIX409','front/parse_decls.cpp:4':'LAZY',
'front/parse_decls.cpp:6':'M','front/parse_stmts.cpp':'X',
'front/parser.cpp:1':'X','front/parser.cpp:3':'M','front/parser.cpp:4':'M','front/parser.cpp:5':'LAZY','front/parser.cpp:6':'LAZY','front/parser.cpp:7':'LAZY',
'front/parser.cpp:8':'LAZY','front/parser.cpp:9':'LAZY','front/parser.cpp:11':'LAZY','front/parser.cpp:12':'LAZY','front/parser.cpp:13':'LAZY','front/parser.cpp:14':'X',
'front/parser.cpp:15':'LAZY','front/parser.cpp:18':'INDEX or MEMO','front/parser.cpp:19':'LAZY','front/parser.cpp:20':'LAZY','front/parser.cpp:22':'LAZY','front/parser.cpp:23':'LAZY',
'front/parser.cpp:24':'INDEX or MEMO','front/parser.cpp:26':'INDEX or MEMO','front/parser.cpp:27':'INDEX or MEMO',
'front/parser.cpp:28':'X','front/parser.cpp:29':'X','front/parser.cpp:30':'X','front/parser.cpp:31':'X','front/parser.cpp:32':'LINK','front/parser.cpp:33':'LINK',
'front/parser.h':'X',
'front/parser_impl.h:0':'LAZY','front/parser_impl.h:1':'X','front/parser_impl.h:2':'X','front/parser_impl.h:3':'X','front/parser_impl.h:4':'INDEX',
'front/parser_impl.h:6':'SIG','front/parser_impl.h:7':'ARMS','front/parser_impl.h:8':'X','front/parser_impl.h:9':'X','front/parser_impl.h:10':'X',
'front/parser_impl.h:12':'LAZY','front/parser_impl.h:13':'LAZY','front/parser_impl.h:14':'LAZY','front/parser_impl.h:15':'SCR','front/parser_impl.h:16':'SCR','front/parser_impl.h:17':'LAZY',
'front/parser_state.cpp:0':'LAZY','front/parser_state.cpp:1':'M','front/parser_state.cpp:2':'MEMO','front/parser_state.cpp:3':'M',
'front/preprocess.cpp':'HDR','front/preprocess.cpp:15':'X','front/preprocess.cpp:16':'X','front/preprocess.cpp:19':'X','front/preprocess.cpp:26':'X',
**{f'front/preprocess.cpp:{k}':'M' for k in (17,18,20,21,23,24,25,39,40,42)},
'front/sema_classes.cpp:0':'ACC','front/sema_classes.cpp:1':'INDEX or MEMO','front/sema_classes.cpp:2':'LAZY','front/sema_classes.cpp:3':'M','front/sema_classes.cpp:4':'LAZY',
'front/sema_classes.cpp:5':'ARMS','front/sema_classes.cpp:6':'ARMS','front/sema_classes.cpp:7':'ARMS',
'front/sema_consteval.cpp':'LAZY','front/sema_exceptions.cpp':'X','front/sema_exprs.cpp':'SCR','front/sema_funcptr.cpp':'WIDE',
'front/sema_overload.cpp:0':'SIG','front/sema_overload.cpp:1':'MEMO','front/sema_overload.cpp:2':'MEMO','front/sema_overload.cpp:3':'SIG','front/sema_overload.cpp:4':'LAZY',
'front/sema_overload.cpp:5':'INDEX or MEMO','front/sema_overload.cpp:6':'INDEX or MEMO','front/sema_overload.cpp:7':'INDEX or MEMO','front/sema_overload.cpp:9':'SIG',
'front/sema_overload.cpp:10':'INDEX or MEMO','front/sema_overload.cpp:11':'SIG','front/sema_overload.cpp:12':'LAZY','front/sema_overload.cpp:13':'LAZY',
'front/sema_overload.cpp:14':'INDEX','front/sema_overload.cpp:15':'INDEX','front/sema_overload.cpp:16':'INDEX','front/sema_overload.cpp:18':'HFR','front/sema_overload.cpp:19':'INDEX',
'front/sema_overload.cpp:20':'INDEX','front/sema_overload.cpp:21':'HFR','front/sema_overload.cpp:22':'HFR','front/sema_overload.cpp:24':'HFR',
'front/sema_overload.cpp:27':'MEMO','front/sema_overload.cpp:29':'INDEX','front/sema_overload.cpp:31':'INDEX','front/sema_overload.cpp:32':'MEMO','front/sema_overload.cpp:33':'MEMO',
'front/sema_templates.cpp':'LAZY','front/sema_templates.cpp:0':'MEMO','front/sema_templates.cpp:1':'MEMO','front/sema_templates.cpp:3':'M',
'ir/pipeline.cpp':'M','support/common.h':'SW','support/support.cpp':'X',
}
E={}
MIX={}
def e(k,c,*subs): E[k]=(c,subs)
def only(tag,text,alt=None):
    text=text.strip('\n')
    return f'//@if {tag}\n{text}\n'+(f'//@else\n{alt.strip(chr(10))}\n' if alt else '')+'//@end'
def lines(tag,*ls): return [(l,only(tag,l)) for l in ls]

e('driver/main.cpp:16','M or X',)
MIX['driver/main.cpp:16']='''
//@if M
    if (memlog) std::fprintf(stderr, "MEM tokens %zu\\n", lx.tokens.size() - user_start);
//@end
//@if X
    Ftl::free_parser = (!parse_setup.more && units && units->size() > 64) || std::getenv("FTLC_TEARDOWN");
//@else
    Ftl::free_parser = (units && units->size() > 64) || std::getenv("FTLC_TEARDOWN");
//@end
'''; del E['driver/main.cpp:16']
MIX['front/parser.cpp:0']='''
//@if LAZY
    if (tu_main_lines_ && !parse_setup.main_optional) lazy_all_ = lazy_all_set_ & 1;  // an object file needs all its functions
//@end
//@if M
    struct Stats {
        Parser* p;
        ~Stats() {
            const auto& s = p->op_stats_;
            if (std::getenv("FTLC_FAST_STATS"))
                std::fprintf(stderr, "OPMEMO asked %zu no-key %zu hit %zu fresh %zu stale: sym %zu any %zu view %zu; stored %zu; checked %zu of %zu\\n",
                             usize(s.asked), usize(s.no_key), usize(s.hit), usize(s.fresh), usize(s.by_sym), usize(s.by_any), usize(s.by_view), usize(s.stored), usize(s.checked_to), usize(s.checked_from));
        }
    } stats{this};
//@end
'''
e('front/parser.cpp:2','LAZY',*lines('X','        write_learned();'))
MIX['front/parser.cpp:10']='''
//@if X
    if (pos_ < tu_start_ || inst_view_ || class_inst_depth_ || (fn_ && fn_->inst_depth) || in_runtime() || (!cxx() && !share_c_headers)
//@else
//@if LAZY
    if (pos_ < tu_start_ || inst_view_ || class_inst_depth_ || (fn_ && fn_->inst_depth) || in_runtime() || !cxx()
//@else
    if (pos_ < tu_start_ || class_inst_depth_ || (fn_ && fn_->inst_depth) || in_runtime() || !cxx()
//@end
//@end
'''
NEWG='    bool group_end = unit_langs_ ? lang_at(pos_ - 1) != lang_at(pos_) || (!lang_at(pos_ - 1) && (!share_c_headers || (peek().kind == Tok::Eof && !files_left()))) : !cxx();'
OLDG='    bool group_end = unit_langs_ ? lang_at(pos_ - 1) != lang_at(pos_) || !lang_at(pos_ - 1) : !cxx();'
FC='''    // `cxx()` may already speak of the next file here.
    if (const bool was_cxx = unit_langs_ ? lang_at(pos_ - 1) : cxx(); was_cxx) cxx_unit_seen_ = true;
    else if (unit_langs_ && !cxx_unit_seen_ && lang_at(pos_)) forget_c_types();'''
e('front/parser.cpp:16','LAZY',(NEWG,only('X',NEWG,OLDG)),(FC,only('X',FC)),
  ('// C files came first, and now the C++ files begin.','//@if X\n// C files came first, and now the C++ files begin.'),
  ('void Parser::unit_needs() {','//@end\nvoid Parser::unit_needs() {'))
GR='    if (BodyClock::on && group_end && keep) std::fprintf(stderr, "GROUP locals %zu tags %zu undo %zu, unit %zu\\n", group_local_.size(), group_tags_.size(), group_undo_.size(), tu_count_);'
e('front/parser.cpp:17','LAZY',*lines('M',GR))
OP='    if (BodyClock::on && open_group_ != unit_views_[k].group) std::fprintf(stderr, "OPEN unit %zu of %zu, group %zu of %zu names %zu\\n", k, unit_views_.size(), unit_views_[k].group, group_views_.size(), unit_views_[k].names.size());'
e('front/parser.cpp:21','LAZY',*lines('M',OP,'    ++unit_opens_;'))
MIX['front/parser.cpp:25']='''
//@if INDEX
                if (prev) prev->next_overload = nullptr, ++chain_gen_, chain_cut(prev->name);
//@else
//@if MEMO
                if (prev) prev->next_overload = nullptr, chain_cut(prev->name);
//@else
                if (prev) prev->next_overload = nullptr;
//@end
//@end
'''
SK='    ++lazy_skipped_;'
Q='    if (f->referenced) f->queued = true, f->queued_by = nullptr, lazy_queue_.push_back(f), ++lazy_at_once_;'
e('front/parse_decls.cpp:5','LAZY',*lines('M',SK),(Q,only('M',Q,Q.replace(', ++lazy_at_once_',''))))

# --- operator lookup: index (INDEX), result memo (MEMO), friends of unrelated classes (HFR), a conversion memo that did not help (X), self checks (M)
MIX['front/parser_impl.h:5']='''
//@if INDEX
    struct OpFilter {
        const AdlSet* as;
//@if X
        const Vec<Expr*>* operands;
//@end
        u8 reject[2];     // operand can never convert to an enumeration
        Type* en[2];      // operand's own enumeration
        Type* cls[2];     // operand's class, if it has no conversion functions
        bool scalar[2];   // operand is a number or enumeration
//@if X
        u64 bits[2];      // value category and the like; 0: do not memoize conversions of this operand
//@end
    };
//@if X
    struct ConvBad { const Type *to, *from; u64 bits; bool bad; };
    UnorderedMap<u64, ConvBad> conv_bad_;
//@end
//@end
//@if MEMO or (INDEX and X)
    u64 operand_bits(Expr* a);
//@end
//@if INDEX
//@if X
    bool conv_never(Func* f, Type* p, Expr* a, u64 bits);
//@end
    // Compact copy of one overload chain (or deleted-function list) of an operator, so that a lookup does not walk every Func.
//@if X
    struct OpRow { Func* f; Type* en[2]; Type* cls[2]; Type* param[2]; u32 at; bool closed[2]; };
//@else
    struct OpRow { Func* f; Type* en[2]; Type* cls[2]; u32 at; bool closed[2]; };
//@end
    struct OpChain {
        Func* tail = nullptr;
        u64 gen = 0;
        u32 n = 0;
        Vec<OpRow> open;
        UnorderedMap<StructDef*, Vec<OpRow>> hidden;
    };
    UnorderedMap<Func*, OpChain*> op_chains_;
    struct OpDeleted { usize n = 0; u64 gen = 0; Vec<OpRow> rows; };
    UnorderedMap<u32, OpDeleted> op_deleted_;
    u64 chain_gen_ = 1;
//@end
//@if INDEX or MEMO
    void chain_cut(u32 sym) {
        if (sym < op_sym_.size() && op_sym_[sym] == 2) {
//@if INDEX
            ++chain_gen_;
//@end
//@if MEMO
            if (sym >= op_gen_.size()) op_gen_.resize(op_sym_.size(), 0);
            ++op_gen_[sym];  // what a remembered lookup of this operator chose may be gone, or no longer the best
//@end
        }
    }
//@end
//@if INDEX
    OpRow op_row(Func* f, u32 at);
    OpFilter op_filter(const AdlSet* as, const Vec<Expr*>& operands);
    bool op_never(OpRow& r, const OpFilter& flt);
    void op_deleted(u32 sym, const Vec<Func*>& all, const Vec<Expr*>& operands, Vec<Func*>& out);
//@end
//@if MEMO
    void op_view_change(const Func* f, u32 sym) {
        if (!f->view_kept && sym < op_gen_.size()) ++op_gen_[sym];
    }
//@end
//@if INDEX
    void op_candidates(Func* head, const OpFilter& flt, Vec<Func*>& out);
//@end
'''
ST='    struct { u64 asked, no_key, hit, fresh, by_sym, by_any, by_view, stored, checked_from, checked_to; } op_stats_ = {};'
e('front/parser_impl.h:11','MEMO',(ST,only('M',ST)),*lines('M','    u64 any_gen_ = 0;'))
R1='    OpRow r{f, {nullptr, nullptr}, {nullptr, nullptr}, {nullptr, nullptr}, at, {false, false}};'
R2='''        Type* whole = p;'''
R3='''        if (p->is_struct() && p->is_class() && p->sd) r.param[i] = whole;'''
F1='    OpFilter r{as, &operands, {0, 0}, {nullptr, nullptr}, {nullptr, nullptr}, {false, false}, {0, 0}};'
F2='        r.bits[i] = operand_bits(operands[i]);'
C1='''    static const bool conv = fast_on("FTLC_FAST_CONV");
    if (conv)
        for (int i = 0; i < 2; ++i)
            if (r.param[i] && flt.bits[i] && conv_never(r.f, r.param[i], (*flt.operands)[i], flt.bits[i])) return true;'''
K1='''    static const bool check = std::getenv("FTLC_FAST_CHECK") != nullptr;
    if (check) [[unlikely]] {
        usize k = 0;
        u32 at = 0;
        for (Func* f = head; f; f = f->next_overload) {
            if (f->hidden_in && f->hidden_in->is_class() && !contains(flt.as->classes, f->hidden_in->sd, &Type::sd)) { ++at; continue; }
            OpRow row = op_row(f, at++);
            if (op_never(row, flt)) continue;
            // The walk may drop more than the index did: testing a conversion can complete a class.
            while (k < got.size() && got[k].second != f) ++k;
            if (k >= got.size()) fatal(f->loc, "internal: stale operator index ({})", Types::signature(f));
            ++k;
        }
    }'''
def _op17():
    new='''
//@if INDEX
@@ROW
//@end
//@if MEMO or (INDEX and X)
@@BITS
//@end
//@if INDEX and X
@@CONV
//@end
//@if INDEX
@@REST
void Parser::adl_cands(u32 sym, Vec<Expr*>& args, const Entry* seen, Vec<TArg>* explicit_args, Vec<Func*>& cands, const OpFilter* flt) {
//@else
void Parser::adl_cands(u32 sym, Vec<Expr*>& args, const Entry* seen, Vec<TArg>* explicit_args, Vec<Func*>& cands) {
//@end
'''
    return new
from groups import groups as _g
import os as _os
_h=_os.environ['QT_ROOT']+'/scratch/'
_g17=_g(_h+'ftlcfix28/src/front/sema_overload.cpp',_h+'bc/re28/tree/src/front/sema_overload.cpp')[0][17][2]
def _cut(a,b):
    i=next(k for k,l in enumerate(_g17) if l.startswith(a)); j=next(k for k,l in enumerate(_g17) if l.startswith(b)); return '\n'.join(_g17[i:j])
def _rep(t,*p):
    for a,b in p: assert t.count(a)==1,a; t=t.replace(a,b)
    return t
_row=_cut('Parser::OpRow Parser::op_row','u64 Parser::operand_bits'); _bits=_cut('u64 Parser::operand_bits','// Whether no conversion takes')
_conv=_cut('// Whether no conversion takes','bool Parser::op_never'); _rest=_cut('bool Parser::op_never','void Parser::adl_cands')
_row=_rep(_row,(R1,only('X',R1,'    OpRow r{f, {nullptr, nullptr}, {nullptr, nullptr}, at, {false, false}};')),(R2,only('X',R2)),(R3,only('X',R3)),
    (F1,only('X',F1,'    OpFilter r{as, {0, 0}, {nullptr, nullptr}, {nullptr, nullptr}, {false, false}};')),(F2,only('X',F2)))
_rest=_rep(_rest,(C1,only('X',C1)),(K1,only('M',K1)))
MIX['front/sema_overload.cpp:17']=_op17().replace('@@ROW',_row).replace('@@BITS',_bits).replace('@@CONV',_conv).replace('@@REST',_rest)
MIX['front/sema_overload.cpp:8']='''
//@if SIG
//@if M
        static const bool fast = fast_on("FTLC_FAST_SIG"), check = std::getenv("FTLC_FAST_CHECK") != nullptr;
//@else
        static const bool fast = fast_on("FTLC_FAST_SIG");
//@end
        u64 h = fast ? sig_hash(ty) : 0;
        for (Func* f = td->plain; f; plain_last = f, f = f->next_overload) {
            if (fast) {
                if (f->sig_ty != f->ty) f->sig_ty = f->ty, f->sig_hash = sig_hash(f->ty);
//@if M
                if (f->sig_hash != h) {
                    if (check && same_signature(f->ty, ty)) [[unlikely]] fatal(loc, "internal: signature hash");
                    continue;
                }
//@else
                if (f->sig_hash != h) continue;
//@end
            }
//@else
        for (Func* f = td->plain; f; f = f->next_overload)
//@end
'''
MIX['front/sema_overload.cpp:23']='''
//@if INDEX
            if (flt) {
                Vec<Func*> some;
                op_candidates(static_cast<Func*>(e->p), *flt, some);
//@if HFR
                for (Func* f : some)  // the index leaves out the friends of other classes, as `foreign` does
                    if (!hidden(f) && (f->runtime || own(f->ns))) {
                        cands.push_back(f);
                        if (f->own_entry) owned.push_back(f);
                    }
//@else
                for (Func* f : some)
                    if (!hidden(f) && (f->runtime || own(f->ns))) cands.push_back(f);
//@end
            } else
//@end
'''
MIX['front/sema_overload.cpp:25']='''
//@if INDEX
            if (!explicit_args && flt) {
                Vec<Func*> some;
                op_candidates(first->plain, *flt, some);
                for (Func* f : some)
//@else
            if (!explicit_args)
                for (Func* f = first->plain; f; f = f->next_overload)
//@if HFR
                    if (!foreign(f))
//@end
//@end
'''
MIX['front/sema_overload.cpp:26']='''
//@if INDEX
            } else if (!explicit_args)
                for (Func* f = first->plain; f; f = f->next_overload)
//@if HFR
                    if (!foreign(f) && (f->runtime || own(f->ns))) cands.push_back(f);
//@else
                    if (f->runtime || own(f->ns)) cands.push_back(f);
//@end
//@end
'''
MIX['front/sema_overload.cpp:30']='''
//@if INDEX or HFR
        if (lean) return;
//@if INDEX
        if (flt) {
            Vec<Func*> some;
            op_candidates(f, *flt, some);
            usize before = cands.size();
            for (Func* c : some)
                if (!contains(cands.begin(), cands.begin() + before, c)) cands.push_back(c);
            return;
        }
//@end
//@if HFR
        if (!adl_filter_) return append_chain(cands, f, [](const Func*) { return true; });
        const Vec<Type*> work = adl_set(operands).classes;
        append_chain(cands, f, [&](const Func* f) {
            return !(f->hidden_in && f->hidden_in->is_class()) || contains(work, f->hidden_in->sd, &Type::sd);
        });
//@else
        append_chain(cands, f, [](const Func*) { return true; });
//@end
//@else
        if (!lean) append_chain(cands, f, [](const Func*) { return true; });
//@end
'''
MIX['front/sema_overload.cpp:28']='''
//@if MEMO
//@if M
    static const bool memo_on = fast_on("FTLC_FAST_OPMEMO"), memo_check = std::getenv("FTLC_FAST_CHECK") != nullptr;
//@else
    static const bool memo_on = fast_on("FTLC_FAST_OPMEMO");
//@end
    OpMemo mk;
    u64 mkey = memo_on && !verify_memos() ? op_memo_key(sym, operands, exact, mk) : 0;
    u32 access_before = access_asked_;
    int diags_before = diag_errors() + diag_warnings();
    bool soft_failed = sfinae_fail_;
    auto finish = [&](Func* f, bool pick_only) -> Expr* {
        last_op_fn_ = f;
        if (pick_only) return operands[0];
        if (f->cls)
            check_func_access(operands[0]->ty->is_class() ? operands[0]->ty : f->cls, f, loc);
        if (f->is_virtual) return virtual_call(f, operands, loc);
        return call_func(f, std::move(operands), loc, f->cls && f->is_static);
    };
//@if M
    Func* expect = nullptr;
    bool expecting = false;
    if (memo_on) {
        ++op_stats_.asked;
        if (!mkey) ++op_stats_.no_key;
        else if (auto it = op_memo_.find(mkey); it == op_memo_.end()) ++op_stats_.fresh;
        else if (const OpMemo& m = it->second; !m.k.same(mk.k) || m.kind[0] != mk.kind[0] || m.kind[1] != mk.kind[1] || m.scope != mk.scope) ++op_stats_.fresh;
        else if (m.view != mk.view || (m.unit != UINT64_MAX - 1 && m.unit != mk.unit)) ++op_stats_.by_view;
        else if (!m.f && m.ns != mk.ns) ++op_stats_.by_any;
        else if (m.sym_gen != mk.sym_gen) ++op_stats_.by_sym;
        else {
            ++op_stats_.hit;
            expect = m.f;
            if (!memo_check) {
                no_lean_ = false;
                bool pick_only = exchange(pick_only_, false);
                return expect ? finish(expect, pick_only) : nullptr;
            }
            expecting = true, ++op_stats_.checked_from;
        }
    }
//@else
    if (mkey)
        if (auto it = op_memo_.find(mkey); it != op_memo_.end())
            // `unit` UINT64_MAX - 1: no candidate was hidden from any file, so the file that asks does not matter.
            if (const OpMemo& m = it->second; m.k.same(mk.k) && m.kind[0] == mk.kind[0] && m.kind[1] == mk.kind[1] && m.scope == mk.scope
                && m.view == mk.view && (m.unit == UINT64_MAX - 1 || m.unit == mk.unit) && (m.f || m.ns == mk.ns) && m.sym_gen == mk.sym_gen) {
                Func* f = m.f;
                no_lean_ = false;
                bool pick_only = exchange(pick_only_, false);
                return f ? finish(f, pick_only) : nullptr;
            }
//@end
    auto settled = [&](Func* f, const Vec<Func*>& cands) {
//@if M
        if (expecting) {
            ++op_stats_.checked_to;
            if (f != expect)
                std::fprintf(stderr, "OPMEMO STALE %s: cached %s, now %s\\n", String(interner().name(sym)).c_str(),
                             expect ? Types::signature(expect).c_str() : "none", f ? Types::signature(f).c_str() : "none");
        }
//@end
        if (!mkey || soft_failed || sfinae_fail_ || access_asked_ != access_before || diag_errors() + diag_warnings() != diags_before) return;
        OpMemo now;
        if (op_memo_key(sym, operands, exact, now) != mkey || now.sym_gen != mk.sym_gen) return;
        now.f = f, now.k.gen = 0;
        if (none_of(cands, [](Func* c) { return c->view_kept; })) now.unit = UINT64_MAX - 1;
//@if M
        op_memo_[mkey] = now, ++op_stats_.stored;
//@else
        op_memo_[mkey] = now;
//@end
    };
//@end
'''
# --- delayed bodies / friend filter share the switch variable
L1='''    // FTLC_LAZYALL: a body is skipped where it is defined and analysed when something needs it.
    int lazy_all_ = 0;  // FTLC_LAZYALL: 1 delayed bodies, 2 friends of unrelated classes are no candidates, 4.. see delay_body
    static inline const int lazy_all_set_ = [] { const char* e = std::getenv("FTLC_LAZYALL"); return e ? std::atoi(e) : 0; }();
    const bool adl_filter_ = lazy_all_set_ & 2;
    usize lazy_skipped_ = 0, lazy_at_once_ = 0;'''
_impl=_g(_h+'ftlcfix28/src/front/parser_impl.h',_h+'bc/re28/tree/src/front/parser_impl.h')[0][18][2]
_t='\n'.join(_impl); assert _t.count(L1)==1
_t=_t.replace(L1,'')
UO='    usize open_unit_ = SIZE_MAX, unit_opens_ = 0;'
_t=_rep(_t,(UO,only('M',UO,'    usize open_unit_ = SIZE_MAX;')))
MIX['front/parser_impl.h:18']='''
//@if LAZY
    // FTLC_LAZYALL: a body is skipped where it is defined and analysed when something needs it.
    int lazy_all_ = 0;  // FTLC_LAZYALL: 1 delayed bodies, 2 friends of unrelated classes are no candidates, 4.. see delay_body
//@end
//@if LAZY or HFR
    static inline const int lazy_all_set_ = [] { const char* e = std::getenv("FTLC_LAZYALL"); return e ? std::atoi(e) : 0; }();
//@end
//@if HFR
    const bool adl_filter_ = lazy_all_set_ & 2;
//@end
//@if LAZY
//@if M
    usize lazy_skipped_ = 0, lazy_at_once_ = 0;
//@end
'''+_t.strip('\n')+'\n//@end\n'
# --- header memo: statistics (M) and shared C headers (X) are kept apart
def _pp44():
    t='\n'.join(_g(_h+'ftlcfix28/src/front/preprocess.cpp',_h+'bc/re28/tree/src/front/preprocess.cpp')[0][44][2])
    s=[]
    def r(a,b=None):
        s.append((a,only('M',a,b)))
    r('''    String miss;
    u64 replayed = 0;''')
    r('''    bool no_replay(auto&& why) {
        if (hs && miss.empty()) miss = why();
        return false;
    }''')
    r('''        auto shadow = [&] { return "name became a macro: " + String(interner().name(*std::ranges::find_if(shadowed[t.n], [&](u32 s) { return macros.contains(s); }))); };
        if (!plain_ok(t.n)) return no_replay(shadow);
        if (kw_env() != t.kw) return no_replay([] { return String("keyword macros"); });''','''        if (!plain_ok(t.n) || kw_env() != t.kw) return false;''')
    r('            ++replayed;')
    r('''                if (value_id(e.a) != e.b) return no_replay([&] { return "value of " + String(interner().name(e.a)) + " now [" + hs_show(value_of(e.a)) + "]"; });''','                if (value_id(e.a) != e.b) return false;')
    r('''                if (is_defined(e.a) != (e.b != 0)) return no_replay([&] { return String(interner().name(e.a)) + (e.b ? " no longer defined" : " now defined"); });''','                if (is_defined(e.a) != (e.b != 0)) return false;')
    r('''                if (!replay_include(e.a, e.b)) return false;
                if (!plain_ok(t.n)) return no_replay(shadow);''','                if (!replay_include(e.a, e.b) || !plain_ok(t.n)) return false;')
    r('''                if (next_counter != i64(e.b)) return no_replay([&] { return String("__COUNTER__"); });''','                if (next_counter != i64(e.b)) return false;')
    r('''        if (kw_env() != t.kw_end) return no_replay([] { return String("keyword macros"); });''','        if (kw_env() != t.kw_end) return false;')
    r('''        if (it == traces.end()) return no_replay([&] { auto l = hs->lost.find(program_files->id[file]); return l == hs->lost.end() ? "no trace of " + hs_name(file) : l->second; });
        if (replay_depth >= 200) return false;''','        if (it == traces.end() || replay_depth >= 200) return false;')
    r('''        if (!memoize) {
            if (hs) hs->reason = "no guard";
            return true;
        }
        miss.clear();
        bool hit = replay_include(file, ctx);
        if (hit) {
            undo.clear();
            if (hs) ++hs->hits;
            return false;
        }
        undo.clear();
        if (hs) hs->reason = miss;
        return true;''','''        if (!memoize) return true;
        bool hit = replay_include(file, ctx);
        undo.clear();
        return !hit;''')
    r('''            && none_of(open_reads, [&](const OpenRead& r) { return file_state[read_file[r.n]] == 3; })) {
            unshareable_now();
            if (hs)
                for (OpenRead& r : open_reads) hs->lost[read_file[r.n]] = "static state in " + hs_name(file);
        }''','''            && none_of(open_reads, [&](const OpenRead& r) { return file_state[read_file[r.n]] == 3; }))
            unshareable_now();''')
    S='    bool sharing() const { return share && (!unit_langs || (*unit_langs)[unit] || (exact && share_c_headers)); }'
    s.append((S,only('X',S,'    bool sharing() const { return share && (!unit_langs || (*unit_langs)[unit]); }')))
    e('front/preprocess.cpp:44','HDR',*s)
_pp44()
# --- timing marks (M) and the forking compile server (X) share a few support functions
MIX['support/parallel.h:0']='''
//@if X
// Fork a copy that can go on compiling: the pool's threads do not exist in the child, so it gets a new pool.
int fork_compiler(bool restart_clock = true);
//@end
//@if M
f64 since_fork();
void stamp(const char* what);
//@end
'''
FK='\n'.join(_g(_h+'ftlcfix28/src/support/support.cpp',_h+'bc/re28/tree/src/support/support.cpp')[0][6][2])
_i=FK.index('int fork_compiler'); 
MIX['support/support.cpp:6']='//@if M\n'+FK[:_i].rstrip('\n')+'\n//@end\n//@if X\n'+FK[_i:]+'\n//@end'
# --- small overlaps, so that each idea also builds without the others
IV='    m.unit = pos_ < tu_start_ || inst_view_ || class_inst_depth_ || (fn_ && fn_->inst_depth) ? ~u64{0} : tu_count_;'
e('front/sema_overload.cpp:27','MEMO',(IV,only('LAZY',IV,IV.replace('inst_view_ || ',''))))
CC='INDEX or MEMO'
A1='''void Parser::add_name(const UnitView::Name& n) {
    if (n.e.kind == EntryKind::Func || n.e.kind == EntryKind::Template) chain_cut(n.sym);'''
A2='''    for (const UnitView::Name& n : ns) {
        if (n.e.kind == EntryKind::Func || n.e.kind == EntryKind::Template) chain_cut(n.sym);'''
def _cc(t): a,b=t.split('\n'); return a+'\n'+only(CC,b)
e('front/parser.cpp:20','LAZY',(A1,_cc(A1)),(A2,_cc(A2)))
_o=E['front/parser.cpp:21'][1]
D1='        case UnitEdit::Deleted: deleted_fns_[u.key].push_back(static_cast<Func*>(u.p)); chain_cut(u.key); break;'
D2='        case UnitEdit::Deleted: std::erase(deleted_fns_[u.key], static_cast<Func*>(u.p)); chain_cut(u.key); break;'
E['front/parser.cpp:21']=('LAZY',_o+tuple((d,only(CC,d,d.replace(' chain_cut(u.key);',''))) for d in (D1,D2)))
