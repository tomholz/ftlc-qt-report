# Compile time: each unscoped enum in a class scans the enumerators of all earlier enums of that class
<!-- first line is the issue title; everything below is the body. posted as #869 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

This is about compile time only. The result is correct, and ftlc is much faster than g++ on the same file. I report it because the repair is small.

**Command:**

```
python3 gen.py 4000 > a.cpp
FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit $?"
```

**Source:**

```python
# gen.py N: a class with N enums of 20 names each
import sys
n = int(sys.argv[1])
print("struct C {")
for i in range(n):
    print(f"    enum E{i} {{ " + ", ".join(f"e{i}_{j}" for j in range(20)) + " };")
print("};\nint main() { return C::e0_0; }")
```

**Expected:** The time is proportional to the number of enums.

**Got:** `exit 0`. Best of 3 runs for ftlc, one for g++ 16.2.1, in seconds:

| Enums | ftlc | ftlc with the change below | g++ |
|---|---|---|---|
| 1000 | 0.05 | 0.00 | 1.00 |
| 2000 | 0.19 | 0.03 | 5.21 |
| 4000 | 0.64 | 0.01 | 24.49 |

From 2,000 to 4,000 enums the time grows 3.4 times.

In a Qt Widgets program compiled in one command, 14,194 enums look at 137 million entries, 0.5% of the time for parsing and analysis (measured with local fixes, because the release cannot compile it yet).

**Cause:** at the end of an enum, `Parser::enum_spec` (`src/front/parse_decls.cpp:2019`) goes through all of `member_shadows_`, `tu_local_` and `group_local_` to give the new constants their final type. Only entries that were added since the start of this enum can match.

**What I tried:** starting at the size that each list had at the start of the enum.

<details>
<summary>Reference patch for 0.4.28</summary>

```diff
--- src/front/parse_decls.cpp
+++ src/front/parse_decls.cpp
@@ -1924,6 +1924,7 @@
         bool vhuge = false, huge_any = false;
         bool wrapped = false;
         Vec<u32> consts;
+        const usize first_shadow = member_shadows_.size(), first_tu = tu_local_.size(), first_group = group_local_.size();
         usize owner_from = owner ? owner->enumerators.size() : 0;
         Vec<i64> c_enum_values;
         EnumDef& def = enums_[enum_ty];
@@ -2016,10 +2017,11 @@
             };
             bool many = consts.size() > 8;
             if (many) sort(consts);
-            for (auto* l : {&member_shadows_, &tu_local_, &group_local_})
-                for (auto& [s, p] : *l)
-                    if ((many ? std::ranges::binary_search(consts, s) : contains(consts, s)) && own(s)
-                        && p == table_[s].back().p)
+            // Only entries that this enum has added can name its constants.
+            for (auto [l, from] : {Pair{&member_shadows_, first_shadow}, Pair{&tu_local_, first_tu}, Pair{&group_local_, first_group}})
+                for (usize i = from; i < l->size(); ++i)
+                    if (auto& [s, p] = (*l)[i]; (many ? std::ranges::binary_search(consts, s) : contains(consts, s)) && own(s)
+                                                && p == table_[s].back().p)
                         p = enum_ty;
             for (u32 sym : consts)
                 if (own(sym)) table_[sym].back().p = enum_ty, forget_lookup(sym);
```

</details>

What I ran: a compiler built from the 0.4.28 source with this change, against an unchanged one built the same way. Both write byte-identical files for ftlc's own source (`src/unity.cpp`, `-O3`) and for the 51 programs in `src/tools/train`, each compiled alone and together with a second C++ file. I have not run ftlc's own tests, because the release does not include them.
