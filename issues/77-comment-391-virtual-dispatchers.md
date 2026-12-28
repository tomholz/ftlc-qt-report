<!-- comment on #391 (virtual call dispatchers are rebuilt for every file that adds a derived class). posted on 2026-12-28: https://github.com/rysana-os/ftlc/issues/391#issuecomment-8150603715 -->
Some more numbers for this on 0.4.28 (x64-linux), with `gen.py` from the issue at larger sizes. With enough files the time grows quickly too, not only the memory.

```
python3 gen.py 400 400
FTLC_NOCACHE=1 ftlc -std=c++20 u*.cpp -o a && ./a; echo "exit $?"
```

Peak memory (maximum resident set size) and time. g++ 16.2.1 compiled one file after the other. The programs run correctly.

| Classes = files | 0.4.28 | with the change from the issue | everything built with the last file | the same classes in 1 file, 0.4.28 | g++ |
|---|---|---|---|---|---|
| 200 | 286 MB, 0.06 s | 72 MB, 0.03 s | 77 MB, 0.02 s | 76 MB, 0.01 s | 39 MB, 2.4 s |
| 400 | 955 MB, 0.15 s | 178 MB, 0.08 s | 181 MB, 0.03 s | 169 MB, 0.03 s | 62 MB, 4.9 s |
| 800 | 3,534 MB, 1.84 s | 276 MB, 0.29 s | 275 MB, 0.07 s | 261 MB, 0.07 s | 104 MB, 9.8 s |
| 1600 | not run | 447 MB, 1.64 s | 434 MB, 0.14 s | 406 MB, 0.13 s | not run |

So the change in the issue (keeping the cases) solves the memory, but not the time: the list of cases is still put together again for every file.

For the column "everything built with the last file" I left out the `build_dispatcher` loop at the end of `Parser::finish_polymorphism` (`src/front/sema_classes.cpp`) unless `peek().kind == Tok::Eof`. **This is not a safe fix.** The small programs are correct, but together with the same change in `build_fn_dispatchers`, a valid Qt Widgets program no longer compiles (`use of undeclared identifier 'qDeleteAll'`). My guess is that a function body that only a dispatcher needs is then analysed when the names of its own file are gone. The column shows what could be gained if the bodies were still found file by file and only the `switch` were built at the end.
