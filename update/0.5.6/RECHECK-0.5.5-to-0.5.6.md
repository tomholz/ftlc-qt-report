# Re-check on a new release

Old: `ftlc 0.5.5 (x64-linux)`. New: `ftlc 0.5.6 (x64-linux)`.

## 1. Issues

First line printed, time and peak memory of each compiler command, as written in the issue text. A row is marked when the result differs, or time or memory differ by more than 30%.

| Text | Issue | Command | Old | New | |
|---|---|---|---|---|---|
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only a.cpp` | ok; 0.55 s, 216 MB | ok; 0.08 s, 228 MB | **CHANGED** |
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only b.cpp` | ok; 0.12 s, 228 MB | ok; 0.07 s, 228 MB |  |
| 74 | #863 | `ftlc -std=c++20 ok.cpp -o ok && ./ok; echo "exit $?"` | exit 0; 0.00 s, 21 MB | exit 0; 0.01 s, 21 MB |  |
| 74 | #863 | `ftlc -std=c++20 fails.cpp -o fails && ./fails; echo "exit $?` | exit 0; 0.00 s, 22 MB | exit 0; 0.00 s, 21 MB |  |
| 74 | #863 | `FTLC_NOCACHE=1 ftlc -std=c++20 chain.cpp -o chain && ./chain` | ok; 0.01 s, 38 MB | ok; 0.01 s, 36 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 2.41 s, 953 MB | exit 0; 2.33 s, 953 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 b.cpp -o b && ./b; echo "exit` | exit 0; 2.49 s, 962 MB | exit 0; 2.26 s, 962 MB |  |
| 76 | #866 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w f*.cpp -o a && ./a; echo "` | exit 0; 0.94 s, 154 MB | exit 0; 0.94 s, 155 MB |  |
| 77 | on #391 | `FTLC_NOCACHE=1 ftlc -std=c++20 u*.cpp -o a && ./a; echo "exi` | exit 0; 0.53 s, 906 MB | exit 0; 0.41 s, 906 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 67 MB | exit 0; 0.01 s, 71 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.58 s, 532 MB | exit 0; 0.55 s, 533 MB |  |
| 79 | #867 | `FTLC_NOCACHE=1 ftlc -std=c++20 -fsyntax-only a.cpp` | ok; 0.05 s, 58 MB | ok; 0.05 s, 57 MB |  |
| 80 | #869 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 85 MB | exit 0; 0.01 s, 85 MB |  |
| 81 | on #386 | `ftlc a.cpp b.cpp -o a && ./a; echo $?` | 1; 0.00 s, 15 MB | 1; 0.00 s, 15 MB |  |
| 82 |  | `ftlc -std=c++26 a.cpp -o a && ./a; echo "exit $?"` | exit 0; 0.00 s, 16 MB | exit 0; 0.00 s, 16 MB |  |
| 82 |  | `ftlc -std=c++26 b.cpp -o b` | ok; 0.00 s, 16 MB | ok; 0.00 s, 16 MB |  |
| 82 |  | `ftlc -std=c++26 c.cpp -o c` | ok; 0.00 s, 16 MB | ok; 0.00 s, 16 MB |  |
| 83 | on #92 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 1; 0.00 s, 16 MB | 0; 0.00 s, 16 MB | **CHANGED** |
| 83 | on #92 | `ftlc -std=c++23 b.cpp -o b && ./b; echo $?` | 1; 0.00 s, 16 MB | 0; 0.00 s, 16 MB | **CHANGED** |
| 84 | #862 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 0; 0.00 s, 18 MB | 0; 0.00 s, 18 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp -o a` | ok; 0.00 s, 40 MB | ok; 0.00 s, 43 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp b.cpp -o a` | ok; 1.19 s, 887 MB | ok; 1.11 s, 886 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.cpp -o a` | ok; 0.01 s, 41 MB | ok; 0.01 s, 41 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.c -o a` | ok; 0.26 s, 470 MB | ok; 0.24 s, 469 MB |  |

Reference patches against the new source: 73 DOES NOT APPLY, 74 DOES NOT APPLY, 75 applies, 76 applies, 79 DOES NOT APPLY, 80 DOES NOT APPLY, 84 DOES NOT APPLY

## 2. Reproducers for what Qt needs (`blockers/repros`)

| Reproducer | Old | New | |
|---|---|---|---|
| `16-inherited-initializer-list-ctor-template.cpp` | exit 0 | exit 0 |  |
| `17-nested-braces-initializer-list.cpp` | exit 0 | exit 0 |  |
| `18-is-scoped-enum-as-base.cpp` | exit 1: 'std::is_scoped_enum' does not name a type | exit 0 | **CHANGED** |
| `20-member-named-like-its-type.cpp` | exit 0 | exit 0 |  |
| `21-void-reverse-iterator-instantiated.cpp` | exit 1: dereferencing 'void*' | exit 1: dereferencing 'void*' |  |
| `22-default-template-argument-sfinae.cpp` | exit 1: call to 'b' is ambiguous | exit 1: call to 'b' is ambiguous |  |
| `23-move-ctor-outside-class` | exit 1: no declaration of 'U' in 'U' matches this definition | exit 1: no declaration of 'U' in 'U' matches this definition |  |
| `24-pthread-clockjoin-null-timeout.c` | exit -11 | exit -11 |  |
| `25-clone-vm-vfork.c` | exit 0 | exit 0 |  |
| `27-template-size-t-argument-with-overload.cpp` | exit 1: 'f<unsigned long:2>(int)' is declared but never defined | exit 1: 'f<unsigned long:2>(int)' is declared but never defined |  |
| `29-inherited-nested-type` | exit 1: expected ')' but found '::' | exit 1: expected ')' but found '::' |  |
| `30-destructor-specialization` | exit 0 | exit 0 |  |
| `43-protected-type-alias-in-default-argument.cpp` | exit 1: 'Int' is a protected member of 'S<N::E>' | exit 1: 'Int' is a protected member of 'S<N::E>' |  |
| `51-static-overload-mixed-c` | exit 0 | exit 0 |  |
| `53-static-operator-mixed-c` | exit 1: call to 'operator~' is ambiguous | exit 1: call to 'operator~' is ambiguous |  |
| `55-using-operator-two-files` | exit 0 | exit 0 |  |
| `59-decltype-member-address-instantiates` | exit 0 | exit 0 |  |
| `83-later-using-directive` | exit 0 | exit 0 |  |

## 3. Our patches against the new source

Dry runs with `patch -F0`. A patch for a fixed issue is expected to fail, or to apply although it is no longer needed: compare with sections 1 and 2.

**One by one on the clean new source** (the parts of the Widgets fixes for 0.5.5, then the whole patches):

| Patch | |
|---|---|
| `update/0.5.5/patches/enumerator-struct.patch` | applies |
| `update/0.5.5/patches/issue-1040.patch` | **fails** (2 hunks or files) |
| `update/0.5.5/patches/issue-116.patch` | applies |
| `update/0.5.5/patches/issue-116c.patch` | applies |
| `update/0.5.5/patches/issue-119.patch` | applies |
| `kit/patches/widgets-fixes-0.5.5.patch` | **fails** (2 hunks or files) |
| `kit/patches/baseline-0.5.5.patch` | **fails** (4 hunks or files) |
| `kit/patches/read-line-scan-0.5.5.patch` | applies |

**In order, each on top of the one before** (a failed patch is left out and the next one is still tried):

| Patch | |
|---|---|
| `kit/patches/baseline-0.5.5.patch` | **fails** (4 hunks or files) |
| `kit/patches/everything-on-baseline-0.5.5.patch` | **fails** (20 hunks or files) |

## 4. Earlier cost issues

| Issue | Command | Old | New | |
|---|---|---|---|---|
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only d.cpp` | ok; 0.01 s, 44 MB | ok; 0.01 s, 44 MB |  |
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only e.cpp` | ok; 0.26 s, 71 MB | ok; 0.27 s, 70 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # cold` | ok; 2.82 s, 3280 MB | ok; 8.00 s, 3920 MB | **CHANGED** |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # unchanged` | ok; 0.01 s, 23 MB | ok; 0.04 s, 23 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # main.cpp edited` | ok; 2.55 s, 3271 MB | ok; 7.48 s, 3907 MB | **CHANGED** |
| #675 | `FTLC_CACHE_VERIFY=1 ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # how m` | function code cache: 16389 reused (verified), 16391 generated; 2.83 s, 3301 MB | function code cache: 16389 reused (verified), 16391 generated; 8.04 s, 3938 MB | **CHANGED** |

## 5. The Widgets program with the new released compiler (`kit/`)

```
exit code 1, 402 errors, wall 87.6 s, CPU 76.6 user + 17.4 system s, 3.73 million page faults, peak memory 8.47 GiB
```

| Errors | Message (names left out) |
|---|---|
| 395 | call to '…' is ambiguous |
| 7 | invalid operands '…' and '…' to binary '…' |

With 0.5.5 this was: exit code 1, 459 errors (`update/0.5.5/`); with 0.4.28: 283 errors.

