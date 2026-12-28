# Reference: the re-check run with 0.4.28 as both old and new compiler

Old: `ftlc 0.4.28 (x64-linux)`. New: `ftlc 0.4.28 (x64-linux)`.

## 1. Issues

First line printed, time and peak memory of each compiler command, as written in the issue text. A row is marked when the result differs, or time or memory differ by more than 30%.

| Text | Issue | Command | Old | New | |
|---|---|---|---|---|---|
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only a.cpp` | ok; 1.96 s, 262 MB | ok; 1.95 s, 262 MB |  |
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only b.cpp` | ok; 0.07 s, 262 MB | ok; 0.07 s, 262 MB |  |
| 74 | #863 | `ftlc -std=c++20 ok.cpp -o ok && ./ok; echo "exit $?"` | exit 0; 0.00 s, 23 MB | exit 0; 0.00 s, 23 MB |  |
| 74 | #863 | `ftlc -std=c++20 fails.cpp -o fails && ./fails; echo "exit $?` | exit 4; 0.12 s, 216 MB | exit 4; 0.11 s, 216 MB |  |
| 74 | #863 | `FTLC_NOCACHE=1 ftlc -std=c++20 chain.cpp -o chain && ./chain` | ok; 0.96 s, 814 MB | ok; 0.95 s, 814 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 1.66 s, 1006 MB | exit 0; 1.67 s, 1006 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 b.cpp -o b && ./b; echo "exit` | exit 0; 1.68 s, 1018 MB | exit 0; 1.69 s, 1018 MB |  |
| 76 | #866 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w f*.cpp -o a && ./a; echo "` | exit 0; 0.89 s, 168 MB | exit 0; 0.85 s, 168 MB |  |
| 77 | on #391 | `FTLC_NOCACHE=1 ftlc -std=c++20 u*.cpp -o a && ./a; echo "exi` | exit 0; 0.15 s, 955 MB | exit 0; 0.14 s, 951 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 68 MB | exit 0; 0.01 s, 68 MB |  |
| 79 | #867 | `FTLC_NOCACHE=1 ftlc -std=c++20 -fsyntax-only a.cpp` | ok; 1.32 s, 63 MB | ok; 1.31 s, 63 MB |  |
| 80 | #869 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.64 s, 82 MB | exit 0; 0.64 s, 84 MB |  |
| 81 | on #386 | `ftlc a.cpp b.cpp -o a && ./a; echo $?` | 1; 0.00 s, 17 MB | 1; 0.00 s, 17 MB |  |
| 82 |  | `ftlc -std=c++26 a.cpp -o a && ./a; echo "exit $?"` | exit 1; 0.00 s, 18 MB | exit 1; 0.00 s, 18 MB |  |
| 82 |  | `ftlc -std=c++26 b.cpp -o b` | b.cpp:4:36: error: expected '(' but found '::'; 0.00 s, 16 MB | b.cpp:4:36: error: expected '(' but found '::'; 0.00 s, 16 MB |  |
| 82 |  | `ftlc -std=c++26 c.cpp -o c` | c.cpp:2:41: error: expected ';' but found 'identifier'; 0.00 s, 17 MB | c.cpp:2:41: error: expected ';' but found 'identifier'; 0.00 s, 17 MB |  |
| 83 | on #92 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 1; 0.00 s, 18 MB | 1; 0.00 s, 18 MB |  |
| 83 | on #92 | `ftlc -std=c++23 b.cpp -o b && ./b; echo $?` | 1; 0.00 s, 18 MB | 1; 0.00 s, 18 MB |  |
| 84 | #862 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 1; 0.00 s, 19 MB | 1; 0.00 s, 19 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp -o a` | ok; 0.00 s, 39 MB | ok; 0.00 s, 40 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp b.cpp -o a` | ok; 0.56 s, 888 MB | ok; 0.57 s, 886 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.cpp -o a` | ok; 0.01 s, 37 MB | ok; 0.01 s, 37 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.c -o a` | ok; 0.19 s, 358 MB | ok; 0.19 s, 358 MB |  |

Reference patches against the new source: 73 applies, 74 applies, 75 applies, 76 applies, 79 applies, 80 applies, 84 applies

## 2. Reproducers for what Qt needs (`blockers/repros`)

| Reproducer | Old | New | |
|---|---|---|---|
| `16-inherited-initializer-list-ctor-template.cpp` | exit 1: no matching constructor for call to 'B(long)' | exit 1: no matching constructor for call to 'B(long)' |  |
| `17-nested-braces-initializer-list.cpp` | exit 0 | exit 0 |  |
| `18-is-scoped-enum-as-base.cpp` | exit 1: 'std::is_scoped_enum' does not name a type | exit 1: 'std::is_scoped_enum' does not name a type |  |
| `20-member-named-like-its-type.cpp` | exit 1: expected '(' but found ')' | exit 1: expected '(' but found ')' |  |
| `21-void-reverse-iterator-instantiated.cpp` | exit 1: dereferencing 'void*' | exit 1: dereferencing 'void*' |  |
| `22-default-template-argument-sfinae.cpp` | exit 1: call to 'b' is ambiguous | exit 1: call to 'b' is ambiguous |  |
| `23-move-ctor-outside-class` | exit 1: no declaration of 'U' in 'U' matches this definition | exit 1: no declaration of 'U' in 'U' matches this definition |  |
| `24-pthread-clockjoin-null-timeout.c` | exit -11 | exit -11 |  |
| `25-clone-vm-vfork.c` | exit 22 | exit 22 |  |
| `27-template-size-t-argument-with-overload.cpp` | exit 1: 'T' does not name a type | exit 1: 'T' does not name a type |  |
| `29-inherited-nested-type` | exit 1: unknown class or namespace 'S' | exit 1: unknown class or namespace 'S' |  |
| `30-destructor-specialization` | exit 1: no declaration of '~' in 'D<Pr>' matches this definition | exit 1: no declaration of '~' in 'D<Pr>' matches this definition |  |
| `43-protected-type-alias-in-default-argument.cpp` | exit 1: 'Int' is a protected member of 'S<N::E>' | exit 1: 'Int' is a protected member of 'S<N::E>' |  |
| `51-static-overload-mixed-c` | exit 1: call to 'f' is ambiguous | exit 1: call to 'f' is ambiguous |  |
| `53-static-operator-mixed-c` | exit 1: call to 'operator~' is ambiguous | exit 1: call to 'operator~' is ambiguous |  |
| `55-using-operator-two-files` | exit 1: call to 'operator==' is ambiguous | exit 1: call to 'operator==' is ambiguous |  |
| `59-decltype-member-address-instantiates` | exit 1: call to deleted copy constructor of 'M' | exit 1: call to deleted copy constructor of 'M' |  |
| `83-later-using-directive` | exit 1: invalid conversion from 'char' to 'int*' | exit 1: invalid conversion from 'char' to 'int*' |  |

## 3. Our patches against the new source

Dry runs with `patch -F0`. A patch for a fixed issue is expected to fail, or to apply although it is no longer needed: compare with sections 1 and 2.

**One by one on the clean new source** (one patch per issue):

| Patch | |
|---|---|
| `blockers/patches/issue-116.patch` | applies |
| `blockers/patches/issue-116c.patch` | applies |
| `blockers/patches/issue-119.patch` | applies |
| `blockers/patches/issue-121.patch` | applies |
| `blockers/patches/issue-122.patch` | applies |
| `blockers/patches/issue-125.patch` | applies |
| `blockers/patches/issue-138.patch` | applies |
| `blockers/patches/issue-168.patch` | applies |
| `blockers/patches/issue-169.patch` | applies |
| `blockers/patches/issue-183.patch` | applies |
| `blockers/patches/issue-184.patch` | applies |
| `blockers/patches/issue-185.patch` | applies |
| `blockers/patches/issue-188.patch` | applies |
| `blockers/patches/issue-190-original-has-regression.patch` | applies |
| `blockers/patches/issue-190.patch` | applies |
| `blockers/patches/issue-202.patch` | applies |
| `blockers/patches/issue-203.patch` | applies |
| `blockers/patches/issue-211.patch` | applies |
| `blockers/patches/issue-212.patch` | applies |
| `blockers/patches/issue-213.patch` | applies |
| `blockers/patches/issue-214.patch` | applies |
| `blockers/patches/six-fixes-0.4.28.patch` | applies |
| `final/patches/baseline-0.4.28.patch` | applies |

**In order, each on top of the ones before** (a failed patch is left out and the next ones are still tried):

| Patch | |
|---|---|
| `final/patches/baseline-0.4.28.patch` | applies |
| `final/patches/everything-on-baseline.patch` | applies |
| `final/patches/pack-element-on-everything.patch` | applies |
| | |
| `patches/series/01-correctness-fixes.patch` | applies |
| `patches/series/02-array-parameter-const.patch` | applies |
| `patches/series/03-switch-helper.patch` | applies |
| `patches/series/04-header-memo.patch` | applies |
| `patches/series/05-operator-index.patch` | applies |
| `patches/series/06-operator-result-memo.patch` | applies |
| `patches/series/07-scratch-release.patch` | applies |
| `patches/series/08-friend-access.patch` | applies |
| `patches/series/09-virtual-dispatcher-cases.patch` | applies |
| `patches/series/10-wide-dispatcher-once.patch` | applies |
| `patches/series/11-hidden-friends.patch` | applies |
| `patches/series/12-signature-hash.patch` | applies |
| `patches/series/13-lazy-link-key.patch` | applies |
| `patches/series/14-delayed-bodies.patch` | applies |
| `patches/series/15-level-switch.patch` | applies |
| `patches/series/16-measuring.patch` | applies |
| `patches/series/17-not-proposed.patch` | applies |
| | |

## 5. Earlier cost issues

| Issue | Command | Old | New | |
|---|---|---|---|---|
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only d.cpp` | ok; 0.01 s, 48 MB | ok; 0.01 s, 48 MB |  |
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only e.cpp` | ok; 1.16 s, 76 MB | ok; 1.15 s, 76 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # cold` | ok; 2.39 s, 3650 MB | ok; 2.40 s, 3653 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # unchanged` | ok; 0.01 s, 20 MB | ok; 0.01 s, 20 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # main.cpp edited` | ok; 1.97 s, 3639 MB | ok; 1.95 s, 3642 MB |  |
| #675 | `FTLC_CACHE_VERIFY=1 ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # how m` | function code cache: 16389 reused (verified), 16391 generated; 2.35 s, 3672 MB | function code cache: 16389 reused (verified), 16391 generated; 2.34 s, 3673 MB |  |

## 4. The Widgets program with the new released compiler (`kit/`)

```
exit code 1, 283 errors, wall 32.6 s, CPU 27.2 user + 9.1 system s, 2.26 million page faults, peak memory 7.54 GiB
```

| Errors | Message (names left out) |
|---|---|
| 274 | call to '…' is ambiguous |
| 7 | invalid operands '…' and '…' to binary '…' |
| 1 | invalid conversion from '…' to '…' |
| 1 | call to deleted copy constructor of '…' |

With 0.4.28 this was: exit code 1, 283 errors (`kit/transcript.txt`, `update/ref-0.4.28/`).

