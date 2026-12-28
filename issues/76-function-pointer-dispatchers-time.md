# Compile time: the dispatchers for function pointers are updated after every C++ file, so the time is quadratic in the number of files
<!-- first line is the issue title; everything below is the body. posted as #866 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

This is about compile time only. The results are correct. #139 is about the memory that these dispatchers need when many C files are linked. This is about time, with C++ files and without any casts.

**Command:**

```
python3 gen.py 800 800
FTLC_NOCACHE=1 ftlc -std=c++20 -w f*.cpp -o a && ./a; echo "exit $?"
```

**Source:** `gen.py N U` writes N blocks, each with 10 function pointer types, spread over U files:

```python
# gen.py N U: N blocks, each with 10 function pointer types of its own, a function for each and a call through it, spread over U files
import sys
n, u = int(sys.argv[1]), int(sys.argv[2])
for f in range(u):
    o = []
    for i in range(f, n, u):
        for j in range(10):
            s = f"{i}_{j}"
            o += [f"struct S{s} {{ int v; }};", f"static int c{s}(S{s}* p) {{ return p->v; }}", f"int (*v{s})(S{s}*) = c{s};",
                  f"int u{s}() {{ S{s} s{{{j}}}; return v{s}(&s); }}"]
    if f == 0:
        o += [f"int u{i}_1();" for i in range(n)]
        o += ["int main() { return (" + " + ".join(f"u{i}_1()" for i in range(n)) + f") != {n}; }}"]
    open(f"f{f}.cpp", "w").write("\n".join(o) + "\n")
```

**Expected:** The same code takes about the same time in 800 files as in one file.

**Got:** `exit 0`. Best of 3 runs for ftlc, one for g++ 16.2.1, in seconds. g++ compiled one file after the other.

| Blocks | ftlc, 1 file | ftlc, one file per block | ftlc with the change below, one file per block | g++, 1 file | g++, one file per block |
|---|---|---|---|---|---|
| 200 | 0.05 | 0.10 | 0.04 | 0.59 | 2.14 |
| 400 | 0.07 | 0.28 | 0.09 | 1.12 | 4.19 |
| 800 | 0.14 | 1.05 | 0.28 | 2.23 | 8.15 |

ftlc is faster than g++ here. But from 400 to 800 files its time grows 3.8 times, and `--time` shows that 93% of it is "parse + sema". In a Qt application with 993 files these dispatchers take about 7% of parsing and analysis (measured with local fixes, because the release cannot compile it yet).

**Cause**, as far as I can tell from the source: `drain_lazy` runs for each file and calls `Parser::build_fn_dispatchers` (`src/front/sema_funcptr.cpp:1637`). That goes through all signatures and all dispatchers of the program so far, and calls `build_fp_wide`, which does the same for its own dispatcher.

**What I tried:** calling `build_fp_wide` only with the last file. This gives the column above. It also helps the example of #139 with 100 files: 2,340 MB before, 1,272 MB after.

<details>
<summary>Reference patch for 0.4.28</summary>

```diff
--- src/front/sema_funcptr.cpp
+++ src/front/sema_funcptr.cpp
@@ -1654,7 +1654,8 @@
         for (auto& [k, fs] : addr_taken_)
             if (auto f = find_if(fs, [](Func* f) { return !f->cls || f->is_static; }); f != fs.end())
                 by_bare[bare(visible_func_type(*f))].push_back(k);
-    changed |= build_fp_wide();
+    // The dispatcher for casted function types covers the whole program: build it with the last file.
+    if (peek().kind == Tok::Eof) changed |= build_fp_wide();
     bool cands_checked = false;
     auto data_sigs = fp_to_data_ ? fp_cast_from_.find(String()) : fp_cast_from_.end();
     for (auto& [key, info] : fp_dispatchers_) {
```

</details>

What I ran: a compiler built from the 0.4.28 source with this change, against an unchanged one built the same way. Both write byte-identical files for ftlc's own source (`src/unity.cpp`, `-O3`) and for the 51 programs in `src/tools/train`, each compiled alone and together with a second C++ file. The programs of this issue and of #139 are byte-identical too. The same change on top of my local fixes gives the same 19 QtCore test programs, byte for byte, and a Qt Widgets program that prints the same. I have not run ftlc's own tests, because the release does not include them.

**What did not work:** doing nothing at all in `build_fn_dispatchers` before the last file. It is faster still (800 files: 0.13 s; #139: 228 MB), and all small programs were correct. But when I did this together with the same change for virtual functions (#391), on top of my local fixes, a Qt Widgets program no longer compiled: `use of undeclared identifier 'qDeleteAll'` in a valid header. My guess is that some function bodies are first needed by a dispatcher, and then they are analysed when the names of their own file are gone. So the bodies probably have to be found file by file, and only the building of the `switch` can wait.
