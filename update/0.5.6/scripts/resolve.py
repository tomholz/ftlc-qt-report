#!/usr/bin/env python3
# resolve.py <tree>...: settles the two conflicts that merge3.sh leaves on 0.5.6
#  parser_impl.h   0.5.6 has our #1040 change itself (td->is_ctor): take 0.5.6's line; "everything" keeps its two other edits to it
#  sema_templates.cpp  0.5.6 added decl_ptr_lazy_ to the line our std::pair part edits: keep both
import re, sys
for t in sys.argv[1:]:
    for f in ("front/parser_impl.h", "front/sema_templates.cpp"):
        p = f"{t}/src/{f}"; s = open(p).read()
        def fix(m):
            new, old, ours = m.group(1), m.group(2), m.group(3)
            if "template_hidden" in s[max(0, m.start() - 200):m.start()]:
                r = new
                if "in_open_file" in ours:
                    r = r.replace("td->pos >= tu_start_", "in_open_file(td->pos)").replace("pattern_lambda_->tmpl == td))", "pattern_lambda_->tmpl == td) || inst_view_)")
                    assert "in_open_file" in r and "inst_view_" in r
                return r
            assert "pair_waits" in ours and "decl_ptr_lazy_" in new
            r = ours.replace("((decl_types_lazy_ && !td->runtime) || pair_waits", "(((decl_types_lazy_ || decl_ptr_lazy_) && !td->runtime) || pair_waits")
            assert r != ours
            return r
        s2, n = re.subn(r"<<<<<<< 0\.5\.6\n(.*?)\|\|\|\|\|\|\| 0\.5\.5\n(.*?)=======\n(.*?)>>>>>>> ours\n", fix, s, flags=re.S)
        if n: open(p, "w").write(s2); print(t, f, n, "settled")
        assert "<<<<<<<" not in s2
