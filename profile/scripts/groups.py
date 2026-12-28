# groups.py <pkl>... : analysis time by subsystem. A sample belongs to the first frame, going from the leaf to the root,
# that is named in the table below, so nested work is charged to the innermost named activity.
# Ranking (pick_overload, pick_ranked, conv_seq, deleted_overload_check) is charged to the operator or call that asked for it.
import pickle,sys,collections
G=[('operator lookup and overload resolution',['Parser::user_operator_found','Parser::user_operator_impl','Parser::comparison_pick','Parser::builtin_vs','Parser::deleted_operator_check','Parser::op_candidates']),
('scratch expressions of requires-expressions',['Parser::scratch_release']),
('call overload resolution',['Parser::call_named','Parser::method_call','Parser::call_overload_set_impl','Parser::call_func','Parser::ctor_call','Parser::method_call_impl','Parser::construct','Parser::ctor_init','Parser::init_class']),
('implicit conversions',['Parser::instantiate_conversion','Parser::best_conversion','Parser::conversion_functions','Parser::implicit_convert','Parser::convert_arg','Parser::probe_convertible']),
('template argument deduction',['Parser::deduce','Parser::deduce_impl','Parser::ruled_out','Parser::unify']),
('constraints and concepts',['Parser::check_constraints_impl','Parser::check_constraints','Parser::constraint_value','Parser::eval_concept','Parser::requires_expr','Parser::check_constraints_uncached','Parser::constraint_ok']),
('constant evaluation',['ConstEval::eval','ConstEval::call','ConstEval::exec','Parser::const_eval','Parser::const_eval_float']),
('template arguments and instance names',['Parser::parse_template_arg_list','Parser::template_args','Parser::type_key_to','Ftl::instance_name','Parser::default_targ_memoized','Parser::instance_key','Parser::type_key']),
('class layout, vtables, implicit members',['Parser::finish_class','Parser::layout_class','Parser::finish_layout','Parser::make_implicit_members','Parser::finish_polymorphism','Parser::implicit_members','Parser::declare_implicit']),
('class template instantiation (rest)',['Parser::instantiate_class_new','Parser::instantiate_class','Parser::class_instance_body_impl','Parser::class_instance_body','Parser::instance_body','Parser::complete_lazy_slow','Parser::build_instance']),
('function template instantiation (signature)',['Parser::instantiate_func','Parser::instantiate_func_impl']),
('function pointer and virtual dispatchers',['Parser::build_fn_dispatchers','Parser::build_fp_wide','Parser::build_dispatcher','Parser::build_callable_manager','Parser::virtual_call','Parser::build_dispatchers']),
('exceptions: can this function throw',['Parser::finish_exceptions','Parser::mark_nothrow','collect_calls']),
('declaring functions: finding the earlier declaration',['Parser::declare_func_impl','Parser::declare_func','Parser::make_method']),
('file views: what this file may see',['Parser::fn_view_hides','Parser::view_hides','Parser::reads_have','Parser::unseen_exact','Parser::note_fn_view','Parser::ns_view_hides','Parser::open_unit','Parser::close_unit','Parser::close_group']),
('friends and access checks',['Parser::friend_spec_ok','Parser::access_classes','Parser::check_access']),
('name lookup',['Parser::lookup','Parser::lookup_ns','Parser::lookup_scopes','Parser::lookup_in','Parser::lookup_q','Parser::lookup_slow','Parser::methods_named','Parser::declare']),
('enums',['Parser::enum_spec']),
('class body (not a template instance)',['Parser::class_body','Parser::struct_spec']),
('declaration parsing',['Parser::decl_spec_impl','Parser::decl_spec','Parser::declarator','Parser::type_name','Parser::top_level_impl','Parser::top_level','Parser::template_decl']),
('statements and expressions',['Parser::primary_full','Parser::unary_full','Parser::unary_operand','Parser::binary_expr','Parser::statement_inner','Parser::block','Parser::postfix_full','Parser::function_block','Parser::method_body','Parser::function_body','Parser::method_body_impl','Parser::function_body_impl','Parser::parse_lazy_body']),
('end of each file: bookkeeping',['Parser::end_translation_unit','Parser::unit_funcs_end','Parser::unit_usings_end']),
('end of program',['Parser::run'])]
M={f:g for g,fs in G for f in fs}
def parse(r): return r[0] and (r[3][-1][0]=='[cut]' or any(x[0]=='Ftl::parse' for x in r[3]))
def group(f): return next((M[x[0]] for x in f if x[0] in M),'other')
if __name__=='__main__':
    tot=collections.defaultdict(list); leaf=collections.defaultdict(collections.Counter); other=collections.Counter()
    for p in sys.argv[1:]:
        P=[r for r in pickle.load(open(p,'rb')) if parse(r)]; c=collections.Counter()
        for r in P:
            g=group(r[3]); c[g]+=1/len(P); leaf[g][r[3][0][0]]+=1
        for g,_ in G+[('other',0)]: tot[g].append(100*c[g])
    for g,v in sorted(tot.items(),key=lambda x:-sum(x[1])):
        n=sum(leaf[g].values())
        print('%5.1f%%  (runs %s)  %s   [%s]'%(sum(v)/len(v),' '.join('%.1f'%x for x in v),g,', '.join('%s %d%%'%(a[:40],100*b/n) for a,b in leaf[g].most_common(4))))
