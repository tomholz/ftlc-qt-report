# Compile time: each `operator co_await` moves all later tokens of the program by one place
<!-- first line is the issue title; everything below is the body. posted as #864 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

This is about compile time only. The result is correct.

**Command:**

```
python3 gen.py 200 > a.cpp
python3 gen.py 200 plain > b.cpp
FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only a.cpp
FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only b.cpp
```

**Source:** `gen.py N` writes N classes with `operator co_await` in front of a table of a million numbers, which stands for the rest of a large program (2 million tokens). With `plain`, the operator is `operator+`.

```python
# gen.py N [plain]: N classes with `operator co_await` (plain: `operator+`), then a table of a million numbers
import sys
n, op = int(sys.argv[1]), "+" if "plain" in sys.argv else " co_await"
print("#include <coroutine>")
for i in range(n):
    print(f"struct A{i} {{ std::suspend_never operator{op}(); }};")
print("const unsigned char t[] = {" + ("1," * 50 + "\n") * 20000 + "0};")
print("int main() { return t[1000000]; }")
```

**Expected:** Both files take about the same time.

**Got:** Best of 3 runs for ftlc, one run for g++ 16.2.1, in seconds:

| N | ftlc, `co_await` | ftlc, `plain` | ftlc with the change below, `co_await` | g++, `co_await` |
|---|---|---|---|---|
| 50 | 0.49 | 0.07 | 0.08 | 0.08 |
| 200 | 1.94 | 0.07 | 0.08 | 0.06 |
| 800 | 7.62 | 0.07 | 0.08 | 0.06 |

The time is proportional to the number of these operators times the number of tokens after them.

It matters in large programs that are compiled in one command. In a Qt application with 993 C++ and C files (about 87 million tokens), this one line took 15.5% of the time for parsing and analysis, about 16 s in a profiled run. (Released ftlc cannot compile that application yet, so I measured it with local fixes for issues I have reported.)

**Cause:** the constructor `Parser::Parser` (`src/front/parser_impl.h:487`) renames `operator co_await` to `__ftl_op_co_await` and removes the second token with `toks_.erase(toks_.begin() + i)`.

**What I tried:** noting the positions in the loop and closing all gaps in one pass after it.

<details>
<summary>Reference patch for 0.4.28</summary>

```diff
--- src/front/parser_impl.h
+++ src/front/parser_impl.h
@@ -470,6 +470,7 @@
             u32 sym_aw = interner().intern("co_await"), sym_y = interner().intern("co_yield"),
                 sym_r = interner().intern("co_return");
             usize co_words = 0;
+            Vec<usize> co_drop;
             bool lib_words = lx.exc_coro_words != 3;
             for (usize i = lx.exc_coro_words == 1 ? toks_.size() : user_start; i < toks_.size(); ++i) {
                 if (toks_[i].kind != Tok::Ident) continue;
@@ -484,13 +485,20 @@
                         && toks_[i - 1].sym == S_operator) {
                         toks_[i - 1].sym = interner().intern("__ftl_op_co_await");
                         has_op_co_await_ = true;
-                        toks_.erase(toks_.begin() + i);
-                        shift_token_tables(i, -1);
-                        peek_lim_ = 0;
-                        --i;
+                        co_drop.push_back(i);
                     }
                 }
             }
+            if (!co_drop.empty()) {
+                usize to = co_drop[0], k = 0;
+                for (usize i = to; i < toks_.size(); ++i) {
+                    if (k < co_drop.size() && co_drop[k] == i) { ++k; continue; }
+                    toks_[to++] = toks_[i];
+                }
+                toks_.resize(to, toks_[0]);
+                for (usize j = co_drop.size(); j-- > 0;) shift_token_tables(co_drop[j], -1);
+                peek_lim_ = 0;
+            }
             if (has_coro_) has_exc_ = true, prog_.has_handlers = true;
             if (has_coro_) coro_room = 2 * (toks_.size() - user_start) + 512 * co_words;
             sym_co_await_ = sym_aw;
```

</details>

What I ran: a compiler built from the 0.4.28 source with this change, against an unchanged one built the same way. Both write byte-identical files for ftlc's own source (`src/unity.cpp`, `-O3`) and for the 51 programs in `src/tools/train`, each compiled alone and together with a second C++ file. The Qt application above, built with the same change on top of my local fixes, differs from the one without it only in the build time stored in it. I have not run ftlc's own tests, because the release does not include them.
