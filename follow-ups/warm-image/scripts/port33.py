exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
f='front/sema_exceptions.cpp'
sub(f,'''    for (usize k = 0, a = 0; k < static_objs_.size() || a < exc_types_.size();) {
''','''    for (usize k = 0, a = 0; k < static_objs_.size() || a < exc_types_.size() || (kept.on && !drained);) {
        if (k == static_objs_.size() && a == exc_types_.size()) {
            drain_lazy(), drained = true;
            continue;
        }
        drained = false;
''')
sub(f,'''    if (!exc_active_) return;
    for (usize k''','''    if (!exc_active_) return;
    bool drained = false;  // a copy of a compile server looks through its (few) new bodies once, not after every type
    for (usize k''')
sub(f,'''        }
        drain_lazy();
    }
    SrcLoc loc{};
    Expr* r = int_lit(0, int_type, loc);
    Var* tv''','''        }
        if (!kept.on || !lazy_queue_.empty()) drain_lazy();
    }
    SrcLoc loc{};
    Expr* r = int_lit(0, int_type, loc);
    Var* tv''')
sub(f,'''            if (f->body && !f->strict_noexcept && f != exc_isa_''','''            if (!f->may_throw && f->body && !f->strict_noexcept && f != exc_isa_''')
# writing to a function object costs a copy a page: only where the value changes
sub(f,'''            f->strict_noexcept = false;
            if (f->name''','''            if (f->strict_noexcept) f->strict_noexcept = false;
            if (f->name''')
sub(f,'''            f->may_throw |= t->may_throw;
            f->exc_checks |= t->exc_checks;
''','''            if (t->may_throw && !f->may_throw) f->may_throw = true;
            if (t->exc_checks && !f->exc_checks) f->exc_checks = true;
''')
sub(f,'''    Vec<Func*> strict;
    for (Func* f : prog_.funcs)
        if (f->strict_noexcept) strict.push_back(f);
    spread_exceptions({}, none, true);
    for (Func* f : strict) f->strict_noexcept = true;
''','''    spread_exceptions({}, none, true);
''')
sub(f,'''    kept.flags.clear();
    for (Func* f : prog_.funcs) {
''','''    kept.flags.clear();
    for (Func* f : prog_.funcs) {
        if (has_coro_ && f->strict_noexcept) f->strict_noexcept = false;
''')
