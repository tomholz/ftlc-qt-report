# A local member function pointer variable `int (n::B<int>::*p)()` is rejected when the class is a template in a namespace
<!-- first line is the issue title; everything below is the body. posted as #862 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

**Command:**

```
ftlc -std=c++23 a.cpp -o a && ./a; echo $?
```

**Source:**

```cpp
// a.cpp
namespace n { template <class T> struct B { int f() { return 0; } }; }
int main() { int (n::B<int>::*p)() = &n::B<int>::f; n::B<int> b; return (b.*p)(); }
```

**Expected:** It compiles and exits 0, as with GCC 16.2.1 (`-std=c++23 -pedantic-errors`).

**Got:**

```
a.cpp:3:28: error: expected '(' but found '::'
  3 │ int main() { int (n::B<int>::*p)() = &n::B<int>::f; n::B<int> b; return (b.*p)(); }
    │                            ^^
    note: 1 follow-on error suppressed

1 error
```

The same happens with an alias template, for example `int (std::remove_cv_t<A>::*p)()`.

It works without the namespace (`B<int>::*`), without the template (`n::A::*`), for a data member (`int n::B<int>::*p`), at namespace scope, as a parameter or class member, and in `using P = int (n::B<int>::*)();`. The last one is a workaround.

**Cause**, as far as I can tell from the source: `Parser::starts_decl` (`src/front/parse_stmts.cpp:3069`) decides whether a statement is a declaration. After the `(` it knows `A::B::*` and `B<...>::*`, but not a mix of the two, so the statement is parsed as an expression.

**What I tried:** one loop that accepts template arguments after any of the names.

<details>
<summary>Reference patch for 0.4.28</summary>

```diff
--- src/front/parse_stmts.cpp
+++ src/front/parse_stmts.cpp
@@ -3068,15 +3068,18 @@
     }
     if (peek(k).kind == Tok::LParen) {
         usize m = k + 1 + (peek(k + 1).kind == Tok::ColonColon);
-        while (peek(m).kind == Tok::Ident && peek(m + 1).kind == Tok::ColonColon) m += 2;
+        while (peek(m).kind == Tok::Ident) {
+            usize j = m + 1;
+            if (peek(j).kind == Tok::Lt && cxx()) {
+                ++j;
+                for (int d = 1; d > 0 && peek(j).kind != Tok::Eof && peek(j).kind != Tok::Semi && peek(j).kind != Tok::LBrace; ++j)
+                    d += peek(j).kind == Tok::Lt ? 1 : peek(j).kind == Tok::Gt ? -1 : peek(j).kind == Tok::Shr ? -2 : 0;
+            }
+            if (peek(j).kind != Tok::ColonColon) break;
+            m = j + 1;
+        }
         if (m > k + 2 && peek(m - 1).kind == Tok::ColonColon && peek(m).kind == Tok::Star) return true;
     }
-    if (peek(k).kind == Tok::LParen && peek(k + 1).kind == Tok::Ident && peek(k + 2).kind == Tok::Lt && cxx()) {
-        usize j = k + 3;
-        for (int d = 1; d > 0 && peek(j).kind != Tok::Eof && peek(j).kind != Tok::Semi && peek(j).kind != Tok::LBrace; ++j)
-            d += peek(j).kind == Tok::Lt ? 1 : peek(j).kind == Tok::Gt ? -1 : peek(j).kind == Tok::Shr ? -2 : 0;
-        if (peek(j).kind == Tok::ColonColon && peek(j + 1).kind == Tok::Star) return true;
-    }
     if (peek(k).kind == Tok::LParen && cxx() && is_ident(S_decltype, k + 1) && peek(k + 2).kind == Tok::LParen) {
         usize j = closer(pos_ + k + 2) + 1;
         if (toks_[j].kind == Tok::ColonColon && toks_[j + 1].kind == Tok::Star) return true;
```

</details>

With it the example and the alias template case exit 0. A declaration whose return type is itself a member of a template, such as `std::vector<int>::size_type (std::vector<int>::*p)() const`, is still rejected. What I ran: a compiler built from the 0.4.28 source with this change, against an unchanged one built the same way. Both write byte-identical files for ftlc's own source (`src/unity.cpp`, `-O3`) and for the 51 programs in `src/tools/train`, each compiled alone and together with a second C++ file. I have not run ftlc's own tests, because the release does not include them.
