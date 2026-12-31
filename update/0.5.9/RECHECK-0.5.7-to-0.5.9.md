# Re-check on a new release

Old: `ftlc 0.5.7 (x64-linux)`. New: `ftlc 0.5.9 (x64-linux)`.

## 1. Issues

First line printed, time and peak memory of each compiler command, as written in the issue text. A row is marked when the result differs, or time or memory differ by more than 30%.

| Text | Issue | Command | Old | New | |
|---|---|---|---|---|---|
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only a.cpp` | ok; 1.85 s, 220 MB | ok; 0.27 s, 221 MB | **CHANGED** |
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only b.cpp` | ok; 0.42 s, 220 MB | ok; 0.22 s, 220 MB | **CHANGED** |
| 74 | #863 | `ftlc -std=c++20 ok.cpp -o ok && ./ok; echo "exit $?"` | exit 0; 0.05 s, 17 MB | exit 0; 0.01 s, 17 MB |  |
| 74 | #863 | `ftlc -std=c++20 fails.cpp -o fails && ./fails; echo "exit $?` | exit 0; 0.07 s, 17 MB | exit 0; 0.00 s, 17 MB | **CHANGED** |
| 74 | #863 | `FTLC_NOCACHE=1 ftlc -std=c++20 chain.cpp -o chain && ./chain` | ok; 0.05 s, 29 MB | ok; 0.05 s, 29 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.09 s, 50 MB | exit 0; 0.07 s, 50 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 b.cpp -o b && ./b; echo "exit` | exit 0; 0.08 s, 56 MB | exit 0; 0.08 s, 56 MB |  |
| 76 | #866 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w f*.cpp -o a && ./a; echo "` | exit 0; 0.33 s, 128 MB | exit 0; 0.32 s, 129 MB |  |
| 77 | on #391 | `FTLC_NOCACHE=1 ftlc -std=c++20 u*.cpp -o a && ./a; echo "exi` | exit 0; 0.12 s, 80 MB | exit 0; 0.13 s, 81 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.05 s, 32 MB | exit 0; 0.02 s, 32 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.99 s, 529 MB | exit 0; 0.85 s, 529 MB |  |
| 79 | #867 | `FTLC_NOCACHE=1 ftlc -std=c++20 -fsyntax-only a.cpp` | ok; 0.08 s, 51 MB | ok; 0.10 s, 51 MB |  |
| 80 | #869 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.04 s, 63 MB | exit 0; 0.10 s, 62 MB | **CHANGED** |
| 81 | on #386 | `ftlc a.cpp b.cpp -o a && ./a; echo $?` | 0; 0.00 s, 13 MB | 0; 0.03 s, 13 MB |  |
| 82 |  | `ftlc -std=c++26 a.cpp -o a && ./a; echo "exit $?"` | exit 0; 0.00 s, 13 MB | exit 0; 0.03 s, 14 MB |  |
| 82 |  | `ftlc -std=c++26 b.cpp -o b` | ok; 0.02 s, 13 MB | ok; 0.00 s, 14 MB |  |
| 82 |  | `ftlc -std=c++26 c.cpp -o c` | ok; 0.03 s, 13 MB | ok; 0.00 s, 14 MB |  |
| 83 | on #92 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 0; 0.00 s, 13 MB | 0; 0.00 s, 13 MB |  |
| 83 | on #92 | `ftlc -std=c++23 b.cpp -o b && ./b; echo $?` | 0; 0.00 s, 13 MB | 0; 0.00 s, 13 MB |  |
| 84 | #862 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 0; 0.00 s, 14 MB | 0; 0.00 s, 14 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp -o a` | ok; 0.04 s, 29 MB | ok; 0.01 s, 29 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp b.cpp -o a` | ok; 1.42 s, 867 MB | ok; 1.19 s, 867 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.cpp -o a` | ok; 0.02 s, 31 MB | ok; 0.01 s, 31 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.c -o a` | ok; 0.38 s, 387 MB | ok; 0.36 s, 387 MB |  |

Reference patches against the new source: 73 DOES NOT APPLY, 74 DOES NOT APPLY, 75 DOES NOT APPLY, 76 DOES NOT APPLY, 79 DOES NOT APPLY, 80 DOES NOT APPLY, 84 DOES NOT APPLY

## 2. Reproducers for what Qt needs (`blockers/repros`)

| Reproducer | Old | New | |
|---|---|---|---|
| `16-inherited-initializer-list-ctor-template.cpp` | exit 0 | exit 0 |  |
| `17-nested-braces-initializer-list.cpp` | exit 0 | exit 0 |  |
| `18-is-scoped-enum-as-base.cpp` | exit 0 | exit 0 |  |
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
| `53-static-operator-mixed-c` | exit 0 | exit 0 |  |
| `55-using-operator-two-files` | exit 0 | exit 0 |  |
| `59-decltype-member-address-instantiates` | exit 0 | exit 0 |  |
| `83-later-using-directive` | exit 0 | exit 0 |  |

## 3. Our patches against the new source

Dry runs with `patch -F0`. A patch for a fixed issue is expected to fail, or to apply although it is no longer needed: compare with sections 1 and 2.

**One by one on the clean new source** (the one-part patches in `update/0.5.7/patches`, then the whole patches):

| Patch | |
|---|---|
| `update/0.5.7/patches/member-body-own-copy.patch` | applies |
| `update/0.5.7/patches/static-of-header-as-argument.patch` | applies |
| `update/0.5.7/patches/template-declared-again.patch` | applies |
| `kit/patches/widgets-fixes-0.5.7.patch` | applies |
| `kit/patches/baseline-0.5.7.patch` | **fails** (2 hunks or files) |

**In order, each on top of the one before** (a failed patch is left out and the next one is still tried):

| Patch | |
|---|---|
| `kit/patches/baseline-0.5.7.patch` | **fails** (2 hunks or files) |
| `kit/patches/everything-on-baseline-0.5.7.patch` | **fails** (21 hunks or files) |

## 4. Earlier cost issues

| Issue | Command | Old | New | |
|---|---|---|---|---|
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only d.cpp` | ok; 0.04 s, 32 MB | ok; 0.01 s, 34 MB |  |
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only e.cpp` | ok; 0.30 s, 57 MB | ok; 0.26 s, 58 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # cold` | ok; 17.05 s, 3992 MB | ok; 17.25 s, 4001 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # unchanged` | ok; 0.26 s, 23 MB | ok; 0.01 s, 23 MB | **CHANGED** |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # main.cpp edited` | ok; 16.84 s, 3974 MB | ok; 16.78 s, 3983 MB |  |
| #675 | `FTLC_CACHE_VERIFY=1 ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # how m` | function code cache: 16389 reused (verified), 16391 generated; 17.27 s, 4023 MB | function code cache: 16389 reused (verified), 16391 generated; 17.43 s, 4021 MB |  |

## 5. The Widgets program with the new released compiler (`kit/`)

```
exit code 1, 3 errors, wall 48.9 s, CPU 35.6 user + 15.8 system s, 3.19 million page faults, peak memory 5.60 GiB
```

| Errors | Message (names left out) |
|---|---|
| 2 | no matching function for call to '…' |
| 1 | redefinition of '…' |

With 0.5.7 this was: exit code 1, 3 errors (`update/0.5.7/`); with 0.5.6: 402; with 0.5.5: 459; with 0.4.28: 283 errors.

