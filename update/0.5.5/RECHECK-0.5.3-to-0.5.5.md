# Re-check on a new release

Old: `ftlc 0.5.3 (x64-linux)`. New: `ftlc 0.5.5 (x64-linux)`.

## 1. Issues

First line printed, time and peak memory of each compiler command, as written in the issue text. A row is marked when the result differs, or time or memory differ by more than 30%.

| Text | Issue | Command | Old | New | |
|---|---|---|---|---|---|
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only a.cpp` | ok; 0.35 s, 210 MB | ok; 0.15 s, 224 MB | **CHANGED** |
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only b.cpp` | ok; 0.21 s, 221 MB | ok; 0.13 s, 227 MB | **CHANGED** |
| 74 | #863 | `ftlc -std=c++20 ok.cpp -o ok && ./ok; echo "exit $?"` | exit 0; 0.00 s, 21 MB | exit 0; 0.00 s, 21 MB |  |
| 74 | #863 | `ftlc -std=c++20 fails.cpp -o fails && ./fails; echo "exit $?` | exit 0; 0.00 s, 21 MB | exit 0; 0.00 s, 22 MB |  |
| 74 | #863 | `FTLC_NOCACHE=1 ftlc -std=c++20 chain.cpp -o chain && ./chain` | ok; 0.01 s, 45 MB | ok; 0.01 s, 36 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 2.38 s, 953 MB | exit 0; 2.47 s, 953 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 b.cpp -o b && ./b; echo "exit` | exit 0; 2.40 s, 962 MB | exit 0; 2.50 s, 962 MB |  |
| 76 | #866 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w f*.cpp -o a && ./a; echo "` | exit 0; 0.98 s, 149 MB | exit 0; 0.94 s, 152 MB |  |
| 77 | on #391 | `FTLC_NOCACHE=1 ftlc -std=c++20 u*.cpp -o a && ./a; echo "exi` | exit 0; 0.43 s, 909 MB | exit 0; 0.50 s, 907 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 72 MB | exit 0; 0.01 s, 71 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.69 s, 523 MB | exit 0; 0.63 s, 532 MB |  |
| 79 | #867 | `FTLC_NOCACHE=1 ftlc -std=c++20 -fsyntax-only a.cpp` | ok; 0.05 s, 57 MB | ok; 0.05 s, 58 MB |  |
| 80 | #869 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 85 MB | exit 0; 0.01 s, 85 MB |  |
| 81 | on #386 | `ftlc a.cpp b.cpp -o a && ./a; echo $?` | 1; 0.00 s, 15 MB | 1; 0.00 s, 15 MB |  |
| 82 |  | `ftlc -std=c++26 a.cpp -o a && ./a; echo "exit $?"` | exit 1; 0.00 s, 16 MB | exit 0; 0.00 s, 16 MB | **CHANGED** |
| 82 |  | `ftlc -std=c++26 b.cpp -o b` | b.cpp:4:36: error: expected '(' but found '::'; 0.00 s, 15 MB | ok; 0.00 s, 16 MB | **CHANGED** |
| 82 |  | `ftlc -std=c++26 c.cpp -o c` | c.cpp:2:41: error: expected ';' but found 'identifier'; 0.00 s, 15 MB | ok; 0.00 s, 16 MB | **CHANGED** |
| 83 | on #92 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 1; 0.00 s, 16 MB | 1; 0.00 s, 16 MB |  |
| 83 | on #92 | `ftlc -std=c++23 b.cpp -o b && ./b; echo $?` | 1; 0.00 s, 16 MB | 1; 0.00 s, 16 MB |  |
| 84 | #862 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 0; 0.00 s, 18 MB | 0; 0.00 s, 18 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp -o a` | ok; 0.00 s, 40 MB | ok; 0.00 s, 42 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp b.cpp -o a` | ok; 1.24 s, 888 MB | ok; 1.15 s, 883 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.cpp -o a` | ok; 0.01 s, 41 MB | ok; 0.01 s, 41 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.c -o a` | ok; 0.29 s, 416 MB | ok; 0.28 s, 434 MB |  |

Reference patches against the new source: 73 DOES NOT APPLY, 74 DOES NOT APPLY, 75 applies, 76 applies, 79 DOES NOT APPLY, 80 DOES NOT APPLY, 84 DOES NOT APPLY

## 2. Reproducers for what Qt needs (`blockers/repros`)

| Reproducer | Old | New | |
|---|---|---|---|
| `16-inherited-initializer-list-ctor-template.cpp` | exit 1: no matching constructor for call to 'B(long)' | exit 0 | **CHANGED** |
| `17-nested-braces-initializer-list.cpp` | exit 0 | exit 0 |  |
| `18-is-scoped-enum-as-base.cpp` | exit 1: 'std::is_scoped_enum' does not name a type | exit 1: 'std::is_scoped_enum' does not name a type |  |
| `20-member-named-like-its-type.cpp` | exit 1: expected '(' but found ')' | exit 0 | **CHANGED** |
| `21-void-reverse-iterator-instantiated.cpp` | exit 1: dereferencing 'void*' | exit 1: dereferencing 'void*' |  |
| `22-default-template-argument-sfinae.cpp` | exit 1: call to 'b' is ambiguous | exit 1: call to 'b' is ambiguous |  |
| `23-move-ctor-outside-class` | exit 1: no declaration of 'U' in 'U' matches this definition | exit 1: no declaration of 'U' in 'U' matches this definition |  |
| `24-pthread-clockjoin-null-timeout.c` | exit -11 | exit -11 |  |
| `25-clone-vm-vfork.c` | exit 22 | exit 0 | **CHANGED** |
| `27-template-size-t-argument-with-overload.cpp` | exit 1: 'T' does not name a type | exit 1: 'f<unsigned long:2>(int)' is declared but never defined | **CHANGED** |
| `29-inherited-nested-type` | exit 1: unknown class or namespace 'S' | exit 1: expected ')' but found '::' | **CHANGED** |
| `30-destructor-specialization` | exit 1: no declaration of '~' in 'D<Pr>' matches this definition | exit 0 | **CHANGED** |
| `43-protected-type-alias-in-default-argument.cpp` | exit 1: 'Int' is a protected member of 'S<N::E>' | exit 1: 'Int' is a protected member of 'S<N::E>' |  |
| `51-static-overload-mixed-c` | exit 1: call to 'f' is ambiguous | exit 0 | **CHANGED** |
| `53-static-operator-mixed-c` | exit 1: call to 'operator~' is ambiguous | exit 1: call to 'operator~' is ambiguous |  |
| `55-using-operator-two-files` | exit 1: call to 'operator==' is ambiguous | exit 0 | **CHANGED** |
| `59-decltype-member-address-instantiates` | exit 1: call to deleted copy constructor of 'M' | exit 0 | **CHANGED** |
| `83-later-using-directive` | exit 1: invalid conversion from 'char' to 'int*' | exit 0 | **CHANGED** |

## 3. Our patches against the new source

Dry runs with `patch -F0`. A patch for a fixed issue is expected to fail, or to apply although it is no longer needed: compare with sections 1 and 2.

**One by one on the clean new source** (one patch per issue):

| Patch | |
|---|---|
| `blockers/patches/issue-116.patch` | applies |
| `blockers/patches/issue-116c.patch` | applies |
| `blockers/patches/issue-119.patch` | applies |
| `blockers/patches/issue-121.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-122.patch` | **fails** (5 hunks or files) |
| `blockers/patches/issue-125.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-138.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-168.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-169.patch` | **fails** (3 hunks or files) |
| `blockers/patches/issue-183.patch` | **fails** (4 hunks or files) |
| `blockers/patches/issue-184.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-185.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-188.patch` | **fails** (4 hunks or files) |
| `blockers/patches/issue-190-original-has-regression.patch` | **fails** (3 hunks or files) |
| `blockers/patches/issue-190.patch` | **fails** (14 hunks or files) |
| `blockers/patches/issue-202.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-203.patch` | applies |
| `blockers/patches/issue-211.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-212.patch` | **fails** (3 hunks or files) |
| `blockers/patches/issue-213.patch` | **fails** (2 hunks or files) |
| `blockers/patches/issue-214.patch` | applies |
| `blockers/patches/six-fixes-0.4.28.patch` | **fails** (7 hunks or files) |
| `final/patches/baseline-0.4.28.patch` | **fails** (56 hunks or files) |

**In order, each on top of the ones before** (a failed patch is left out and the next ones are still tried):

| Patch | |
|---|---|
| `final/patches/baseline-0.4.28.patch` | **fails** (56 hunks or files) |
| `final/patches/everything-on-baseline.patch` | **fails** (96 hunks or files) |
| `final/patches/pack-element-on-everything.patch` | applies |
| | |
| `patches/series/01-correctness-fixes.patch` | **fails** (45 hunks or files) |
| `patches/series/02-array-parameter-const.patch` | **fails** (2 hunks or files) |
| `patches/series/03-switch-helper.patch` | applies |
| `patches/series/04-header-memo.patch` | **fails** (16 hunks or files) |
| `patches/series/05-operator-index.patch` | **fails** (5 hunks or files) |
| `patches/series/06-operator-result-memo.patch` | **fails** (6 hunks or files) |
| `patches/series/07-scratch-release.patch` | **fails** (5 hunks or files) |
| `patches/series/08-friend-access.patch` | **fails** (2 hunks or files) |
| `patches/series/09-virtual-dispatcher-cases.patch` | applies |
| `patches/series/10-wide-dispatcher-once.patch` | applies |
| `patches/series/11-hidden-friends.patch` | **fails** (5 hunks or files) |
| `patches/series/12-signature-hash.patch` | **fails** (3 hunks or files) |
| `patches/series/13-lazy-link-key.patch` | applies |
| `patches/series/14-delayed-bodies.patch` | **fails** (24 hunks or files) |
| `patches/series/15-level-switch.patch` | **fails** (2 hunks or files) |
| `patches/series/16-measuring.patch` | **fails** (34 hunks or files) |
| `patches/series/17-not-proposed.patch` | **fails** (47 hunks or files) |
| | |

## 4. Earlier cost issues

| Issue | Command | Old | New | |
|---|---|---|---|---|
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only d.cpp` | ok; 0.01 s, 46 MB | ok; 0.01 s, 44 MB |  |
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only e.cpp` | ok; 0.26 s, 68 MB | ok; 0.27 s, 71 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # cold` | ok; 2.87 s, 3282 MB | ok; 2.88 s, 3281 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # unchanged` | ok; 0.01 s, 23 MB | ok; 0.01 s, 23 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # main.cpp edited` | ok; 2.60 s, 3273 MB | ok; 2.44 s, 3268 MB |  |
| #675 | `FTLC_CACHE_VERIFY=1 ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # how m` | function code cache: 16389 reused (verified), 16391 generated; 2.87 s, 3300 MB | function code cache: 16389 reused (verified), 16391 generated; 2.87 s, 3301 MB |  |

## 5. The Widgets program with the new released compiler (`kit/`)

```
exit code 1, 459 errors, wall 85.4 s, CPU 74.1 user + 14.7 system s, 3.67 million page faults, peak memory 8.32 GiB
```

| Errors | Message (names left out) |
|---|---|
| 308 | call to '…' is ambiguous |
| 144 | cannot deduce template arguments for '…' |
| 7 | invalid operands '…' and '…' to binary '…' |

With 0.4.28 this was: exit code 1, 283 errors (`kit/transcript.txt`, `update/ref-0.4.28/`).

