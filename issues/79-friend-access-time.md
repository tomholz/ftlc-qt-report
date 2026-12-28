# Compile time: access checks in a friend operator are quadratic in the number of classes that befriend an operator of that name
<!-- first line is the issue title; everything below is the body. posted as #867 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

This is about compile time only. The result is correct. From about 1,500 classes on, ftlc is slower than g++ here.

**Command:**

```
python3 gen.py 3000 > a.cpp
FTLC_NOCACHE=1 ftlc -std=c++20 -fsyntax-only a.cpp
```

**Source:**

```python
# gen.py N: N classes, each with a private member and a friend operator== that reads it
import sys
n = int(sys.argv[1])
for i in range(n):
    print(f"class K{i} {{ int a = {i}; friend bool operator==(const K{i} &x, const K{i} &y) {{ return x.a == y.a; }} }};")
print("int main() {\n    int r = 0;")
for i in range(n):
    print(f"    {{ K{i} x, y; r += x == y; }}")
print(f"    return r != {n};\n}}")
```

**Expected:** Checking `x.a` in the `operator==` of one class does not depend on how many other classes have a friend `operator==`.

**Got:** Best of 3 runs, in seconds:

| Classes | ftlc | ftlc with the change below | g++ 16.2.1 |
|---|---|---|---|
| 750 | 0.05 | 0.01 | 0.05 |
| 1500 | 0.21 | 0.03 | 0.13 |
| 3000 | 1.32 | 0.10 | 0.40 |

From 1,500 to 3,000 classes the time grows 6 times.

**Cause:** `Parser::access_classes` (`src/front/sema_classes.cpp:1444`) collects every class that befriends a function called `operator==`. Its `add` looks through the whole result for a repeat before it adds a class. So each access check in such a function makes about n²/2 comparisons.

**What I tried:** adding the classes that befriend a function name without looking for repeats. The callers only ask whether a class is in the result, so a repeat does no harm.

<details>
<summary>Reference patch for 0.4.28</summary>

```diff
--- src/front/sema_classes.cpp
+++ src/front/sema_classes.cpp
@@ -1450,7 +1450,8 @@
         auto it = befrienders_.find(plain_name(name));
         if (it != befrienders_.end())
             for (StructDef* d : it->second)
-                if (!cls || friend_spec_ok(d, cls)) add(d);
+                if (!cls) out.push_back(d);  // a repeat does no harm: the callers only ask whether a class is there
+                else if (friend_spec_ok(d, cls)) add(d);
     };
     bool own = !default_arg_fn_;
     Type *cur = cur_class_, *body = body_class_, *fr = friend_class_;
```

</details>

What I ran: a compiler built from the 0.4.28 source with this change, against an unchanged one built the same way. Both write byte-identical files for ftlc's own source (`src/unity.cpp`, `-O3`) and for the 51 programs in `src/tools/train`, each compiled alone and together with a second C++ file. The same change on top of my local fixes gives the same 19 QtCore test programs, byte for byte, and a Qt Widgets program that prints the same. I have not run ftlc's own tests, because the release does not include them.

With the change, each check still goes through the list once. Looking up the wanted class in `befrienders_` directly would avoid that too.
