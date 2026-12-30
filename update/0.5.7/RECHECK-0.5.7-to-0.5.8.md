# Re-check on a new release

Old: `ftlc 0.5.7 (x64-linux)`. New: `ftlc 0.5.8 (x64-linux)`.

## 1. Issues

First line printed, time and peak memory of each compiler command, as written in the issue text. A row is marked when the result differs, or time or memory differ by more than 30%.

| Text | Issue | Command | Old | New | |
|---|---|---|---|---|---|
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only a.cpp` | ok; 0.23 s, 234 MB | ok; 0.14 s, 238 MB | **CHANGED** |
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only b.cpp` | ok; 0.15 s, 239 MB | ok; 0.10 s, 241 MB |  |
| 74 | #863 | `ftlc -std=c++20 ok.cpp -o ok && ./ok; echo "exit $?"` | exit 0; 0.00 s, 21 MB | exit 0; 0.01 s, 21 MB |  |
| 74 | #863 | `ftlc -std=c++20 fails.cpp -o fails && ./fails; echo "exit $?` | exit 0; 0.00 s, 22 MB | exit 0; 0.00 s, 21 MB |  |
| 74 | #863 | `FTLC_NOCACHE=1 ftlc -std=c++20 chain.cpp -o chain && ./chain` | ok; 0.01 s, 36 MB | ok; 0.02 s, 40 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.06 s, 56 MB | exit 0; 0.06 s, 56 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 b.cpp -o b && ./b; echo "exit` | exit 0; 0.06 s, 62 MB | exit 0; 0.07 s, 62 MB |  |
| 76 | #866 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w f*.cpp -o a && ./a; echo "` | exit 0; 0.34 s, 162 MB | exit 0; 0.24 s, 163 MB |  |
| 77 | on #391 | `FTLC_NOCACHE=1 ftlc -std=c++20 u*.cpp -o a && ./a; echo "exi` | exit 0; 0.08 s, 136 MB | exit 0; 0.07 s, 144 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 71 MB | exit 0; 0.01 s, 72 MB |  |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 1.54 s, 536 MB | exit 0; 1.02 s, 536 MB | **CHANGED** |
| 79 | #867 | `FTLC_NOCACHE=1 ftlc -std=c++20 -fsyntax-only a.cpp` | ok; 0.05 s, 61 MB | ok; 0.05 s, 62 MB |  |
| 80 | #869 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 85 MB | exit 0; 0.01 s, 85 MB |  |
| 81 | on #386 | `ftlc a.cpp b.cpp -o a && ./a; echo $?` | 0; 0.00 s, 16 MB | 0; 0.00 s, 16 MB |  |
| 82 |  | `ftlc -std=c++26 a.cpp -o a && ./a; echo "exit $?"` | exit 0; 0.00 s, 16 MB | exit 0; 0.00 s, 16 MB |  |
| 82 |  | `ftlc -std=c++26 b.cpp -o b` | ok; 0.00 s, 16 MB | ok; 0.00 s, 16 MB |  |
| 82 |  | `ftlc -std=c++26 c.cpp -o c` | ok; 0.00 s, 16 MB | ok; 0.00 s, 16 MB |  |
| 83 | on #92 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 0; 0.00 s, 16 MB | 0; 0.00 s, 16 MB |  |
| 83 | on #92 | `ftlc -std=c++23 b.cpp -o b && ./b; echo $?` | 0; 0.00 s, 16 MB | 0; 0.00 s, 16 MB |  |
| 84 | #862 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 0; 0.00 s, 18 MB | 0; 0.00 s, 18 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp -o a` | ok; 0.00 s, 41 MB | ok; 0.00 s, 39 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp b.cpp -o a` | ok; 2.47 s, 882 MB | ok; 1.83 s, 886 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.cpp -o a` | ok; 0.01 s, 41 MB | ok; 0.01 s, 41 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.c -o a` | ok; 0.29 s, 439 MB | ok; 0.25 s, 445 MB |  |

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
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only d.cpp` | ok; 0.01 s, 44 MB | ok; 0.01 s, 44 MB |  |
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only e.cpp` | ok; 0.23 s, 71 MB | ok; 0.21 s, 73 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # cold` | ok; 17.19 s, 4001 MB | ok; 16.81 s, 4003 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # unchanged` | ok; 0.01 s, 23 MB | ok; 0.01 s, 23 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # main.cpp edited` | ok; 16.25 s, 3989 MB | ok; 14.15 s, 3990 MB |  |
| #675 | `FTLC_CACHE_VERIFY=1 ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # how m` | function code cache: 16389 reused (verified), 16391 generated; 16.35 s, 4022 MB | function code cache: 16389 reused (verified), 16391 generated; 14.52 s, 4027 MB |  |

## 5. The Widgets program with the new released compiler (`kit/`)

```
exit code 1, 3 errors, wall 45.5 s, CPU 34.4 user + 13.4 system s, 2.68 million page faults, peak memory 5.64 GiB
```

| Errors | Message (names left out) |
|---|---|
| 2 | no matching function for call to '…' |
| 1 | redefinition of '…' |

With 0.5.7 this was: exit code 1, 3 errors (`update/0.5.7/`); with 0.5.6: 402; with 0.5.5: 459; with 0.4.28: 283 errors.

