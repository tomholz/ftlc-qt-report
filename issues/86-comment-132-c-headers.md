<!-- comment on #132 (headers are shared between C++ files but not between C files). DRAFT, held: #132 is closed as by design for now and tracked in #90 -->
Still the same on 0.4.28 (x64-linux), with `gen.sh` from the issue. Best of 3 runs, and peak memory (maximum resident set size):

```
sh gen.sh
FTLC_NOCACHE=1 ftlc u*.cpp -o a
FTLC_NOCACHE=1 ftlc u*.c -o a
```

| Files | C++ | C |
|---|---|---|
| 39 | 0.01 s, 37 MB | 0.11 s, 190 MB |
| 80 | 0.01 s, 37 MB | 0.20 s, 358 MB |

gcc 16.2.1 needs 0.73 s and 30 MB for the 39 C files, one after the other.

In a Qt application with 993 C++ and C files, 41.7 million tokens are read again in C files, more than the 28.7 million in C++ files. (Counted on 0.4.26 with local fixes, because the release cannot compile it yet.)
