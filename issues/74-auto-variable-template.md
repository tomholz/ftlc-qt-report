# A `constexpr auto` variable template is computed again at every use, which can end in "token stream capacity exceeded"
<!-- first line is the issue title; everything below is the body. posted as #863 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

ftlc remembers the value of a `constexpr int` variable template for each set of arguments. If it is declared `constexpr auto`, the initializer is parsed and evaluated again at every use. Each use also takes new room in the token stream, so a valid program can fail.

**Command:**

```
python3 count.py 80 int > ok.cpp
ftlc -std=c++20 ok.cpp -o ok && ./ok; echo "exit $?"
python3 count.py 80 auto > fails.cpp
ftlc -std=c++20 fails.cpp -o fails && ./fails; echo "exit $?"
```

**Source:** `count.py` counts the members of a struct by trying `T{any}`, `T{any, any}` and so on, as reflection libraries do. 100 function instances read the count.

```python
# count.py MEMBERS TYPE: 100 function instances read count_members<S>, declared `constexpr TYPE`
import sys
m, kind = int(sys.argv[1]), sys.argv[2]
print(f"""#include <utility>
struct Any {{ template <class T> constexpr operator T() const; }};
template <class T, class... A> constexpr {kind} count_members = [] {{
    if constexpr (requires {{ T{{A{{}}..., Any{{}}}}; }}) return count_members<T, A..., Any>;
    else return sizeof...(A);
}}();
struct S {{ {" ".join(f"int m{i};" for i in range(m))} }};
template <class T, int I> consteval int entry() {{ return int(count_members<T>) + I - I; }}
template <class T, int... I> constexpr int all(std::integer_sequence<int, I...>) {{ return (0 + ... + entry<T, I>()); }}
int main() {{ return all<S>(std::make_integer_sequence<int, 100>{{}}) != 100 * {m}; }}""")
```

**Expected:** `exit 0` both times, as with GCC 16.2.1 (`-std=c++23 -pedantic-errors`).

**Got:** `exit 0` with `int`. With `auto`:

```
ftlc: internal compiler error: token stream capacity exceeded
exit 4
```

## Compile time and memory

`chain.py` shows the cost without packs or constraints: 4,000 function instances read a value that is defined by recursion.

```python
# chain.py DEPTH TYPE: 4000 function instances read depth_of<char, DEPTH>, declared `constexpr TYPE`
import sys
m, kind = int(sys.argv[1]), sys.argv[2]
print(f"""#include <utility>
template <class T, int N> constexpr {kind} depth_of = depth_of<T, N - 1> + 1;
template <class T> constexpr {kind} depth_of<T, 0> = 0;
template <class T, int I> consteval int entry() {{ return depth_of<T, {m}> + I - I; }}
template <class T, int... I> constexpr int all(std::integer_sequence<int, I...>) {{ return (0 + ... + entry<T, I>()); }}
int main() {{ return all<char>(std::make_integer_sequence<int, 4000>{{}}) != 4000 * {m}; }}""")
```

```
python3 chain.py 400 auto > chain.cpp
FTLC_NOCACHE=1 ftlc -std=c++20 chain.cpp -o chain && ./chain
```

Best of 3 runs, and peak memory (maximum resident set size). All these programs exit 0.

| Depth | ftlc, `auto` | ftlc, `int` | ftlc with the change below, `auto` | g++ 16.2.1, `auto` |
|---|---|---|---|---|
| 100 | 0.26 s, 226 MB | 0.01 s, 36 MB | 0.01 s, 39 MB | 0.10 s, 53 MB |
| 200 | 0.50 s, 423 MB | 0.01 s, 37 MB | 0.01 s, 43 MB | 0.10 s, 53 MB |
| 400 | 0.97 s, 814 MB | 0.01 s, 38 MB | 0.01 s, 38 MB | 0.10 s, 54 MB |

The cost with `auto` is proportional to the depth times the number of uses.

I met this with glaze, a JSON library, whose `count_members<T>` is a `constexpr auto` variable template. The workaround in user code is to write the type.

**Cause**, as far as I can tell from the source: in `Parser::var_template_ref` (`src/front/sema_classes.cpp:365`) the condition for `memo` contains `!deduced`. An `auto` template whose initializer starts with `[` is also taken for a lambda object (`once`), even if the lambda is called on the spot and gives a number. That value is not stored either.

**What I tried:** storing type and value for `auto` too, if the value is an integer.

<details>
<summary>Reference patch for 0.4.28</summary>

```diff
--- src/front/parser_impl.h
+++ src/front/parser_impl.h
@@ -2301,6 +2301,7 @@
         return false;
     }
     UnorderedMap<String, i64> var_tmpl_values_;
+    UnorderedMap<String, Pair<Type*, i64>> var_tmpl_autos_;
     UnorderedMap<String, Var*> var_tmpl_objects_;
     struct PendingVarTmpl {
         TemplateDef* td;
--- src/front/sema_classes.cpp
+++ src/front/sema_classes.cpp
@@ -417,6 +417,16 @@
         }
         return done(g);
     }
+    const bool memo_auto = deduced && !ref_decl && cxx() && !any_dep && !lib && !in_pattern_ && (declared_constexpr || vds.is_constexpr);
+    if (memo_auto) {
+        const String key = tkey("");
+        if (auto it = var_tmpl_autos_.find(key); it != var_tmpl_autos_.end()) {
+            pop_scope();
+            restore(st);
+            vtmpl_const_key_ = key;
+            return vtmpl_const_expr_ = int_lit(it->second.second, it->second.first, loc);
+        }
+    }
 parse_init:
     Expr* init;
     if (toks_[pos_ - 1].kind == Tok::LBrace || is(Tok::LBrace) || no_init) {
@@ -525,6 +535,7 @@
         && const_eval(r, &v);
     if (memo_hit && (!known || v != memo_was)) fatal(loc, "internal: variable template memo disagrees");
     if (known && memo) var_tmpl_values_[memo_key] = v;
+    else if (known && memo_auto) var_tmpl_autos_[tkey("")] = {r->ty, v};
     else if (memo && !lib && !unevaluated()) constexpr_failed(primary->name, loc);
     if (known && is_const && r->ty->is_integer() && r->kind != ExprKind::Int) r = int_lit(v, r->ty, loc);
     if (is_const) {
```

</details>

What I ran: a compiler built from the 0.4.28 source with this change, against an unchanged one built the same way. Both write byte-identical files for ftlc's own source (`src/unity.cpp`, `-O3`) and for the 51 programs in `src/tools/train`, each compiled alone and together with a second C++ file. A small test with `auto` variable templates of 15 kinds (`bool`, enums, `float`, lambdas, partial specializations, class members and others) prints the same as with g++. 19 QtCore test programs also print the same as with g++; for those the change was part of a compiler with other local fixes, because the release cannot build QtCore. I have not run ftlc's own tests, because the release does not include them.

**Related:** #202 reports the same internal error for a recursive function template. There the token stream is used up by one evaluation of a large case; here it is used up by repeating a small one.
