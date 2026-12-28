# Re-check on a new release

Old: `ftlc 0.5.0 (x64-linux)`. New: `ftlc 0.5.2 (x64-linux)`.

## 1. Issues

First line printed, time and peak memory of each compiler command, as written in the issue text. A row is marked when the result differs, or time or memory differ by more than 30%.

| Text | Issue | Command | Old | New | |
|---|---|---|---|---|---|
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only a.cpp` | ok; 2.39 s, 213 MB | ok; 1.97 s, 226 MB |  |
| 73 | #864 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only b.cpp` | ok; 0.31 s, 222 MB | ok; 0.16 s, 221 MB | **CHANGED** |
| 74 | #863 | `ftlc -std=c++20 ok.cpp -o ok && ./ok; echo "exit $?"` | exit 0; 0.01 s, 22 MB | exit 0; 0.00 s, 22 MB |  |
| 74 | #863 | `ftlc -std=c++20 fails.cpp -o fails && ./fails; echo "exit $?` | exit 4; 0.25 s, 170 MB | exit 4; 0.11 s, 170 MB | **CHANGED** |
| 74 | #863 | `FTLC_NOCACHE=1 ftlc -std=c++20 chain.cpp -o chain && ./chain` | ok; 1.16 s, 715 MB | ok; 0.82 s, 717 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 2.53 s, 956 MB | exit 0; 2.54 s, 952 MB |  |
| 75 | #865 | `FTLC_NOCACHE=1 ftlc -std=c++20 b.cpp -o b && ./b; echo "exit` | exit 0; 2.01 s, 964 MB | exit 0; 2.60 s, 960 MB |  |
| 76 | #866 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w f*.cpp -o a && ./a; echo "` | exit 0; 0.90 s, 161 MB | exit 0; 1.11 s, 128 MB |  |
| 77 | on #391 | `FTLC_NOCACHE=1 ftlc -std=c++20 u*.cpp -o a && ./a; echo "exi` | exit 0; 0.32 s, 912 MB | exit 0; 0.62 s, 898 MB | **CHANGED** |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.01 s, 72 MB | exit 0; 0.03 s, 32 MB | **CHANGED** |
| 78 | #868 | `FTLC_NOCACHE=1 ftlc -std=c++20 *.cpp -o a && ./a; echo "exit` | exit 0; 0.37 s, 524 MB | exit 0; 0.75 s, 515 MB | **CHANGED** |
| 79 | #867 | `FTLC_NOCACHE=1 ftlc -std=c++20 -fsyntax-only a.cpp` | ok; 1.26 s, 55 MB | ok; 1.29 s, 48 MB |  |
| 80 | #869 | `FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit` | exit 0; 0.68 s, 65 MB | exit 0; 0.68 s, 65 MB |  |
| 81 | on #386 | `ftlc a.cpp b.cpp -o a && ./a; echo $?` | 1; 0.00 s, 15 MB | 1; 0.01 s, 10 MB |  |
| 82 |  | `ftlc -std=c++26 a.cpp -o a && ./a; echo "exit $?"` | exit 1; 0.00 s, 16 MB | exit 1; 0.00 s, 13 MB |  |
| 82 |  | `ftlc -std=c++26 b.cpp -o b` | b.cpp:4:36: error: expected '(' but found '::'; 0.00 s, 11 MB | b.cpp:4:36: error: expected '(' but found '::'; 0.01 s, 10 MB |  |
| 82 |  | `ftlc -std=c++26 c.cpp -o c` | c.cpp:2:41: error: expected ';' but found 'identifier'; 0.00 s, 11 MB | c.cpp:2:41: error: expected ';' but found 'identifier'; 0.00 s, 11 MB |  |
| 83 | on #92 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 1; 0.01 s, 13 MB | 1; 0.00 s, 13 MB |  |
| 83 | on #92 | `ftlc -std=c++23 b.cpp -o b && ./b; echo $?` | 1; 0.00 s, 13 MB | 1; 0.00 s, 13 MB |  |
| 84 | #862 | `ftlc -std=c++23 a.cpp -o a && ./a; echo $?` | 1; 0.00 s, 11 MB | 1; 0.00 s, 11 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp -o a` | ok; 0.02 s, 28 MB | ok; 0.01 s, 28 MB |  |
| 85 | on #393 | `FTLC_NOCACHE=1 ftlc a.cpp b.cpp -o a` | ok; 1.49 s, 866 MB | ok; 1.24 s, 866 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.cpp -o a` | ok; 0.01 s, 41 MB | ok; 0.03 s, 32 MB |  |
| 86 | on #132 | `FTLC_NOCACHE=1 ftlc u*.c -o a` | ok; 0.29 s, 508 MB | ok; 0.32 s, 379 MB |  |

Reference patches against the new source: 73 DOES NOT APPLY, 74 applies, 75 applies, 76 applies, 79 applies, 80 applies, 84 applies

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

## 4. Earlier cost issues

| Issue | Command | Old | New | |
|---|---|---|---|---|
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only d.cpp` | ok; 0.05 s, 34 MB | ok; 0.03 s, 34 MB |  |
| #493 | `FTLC_NOCACHE=1 ftlc -std=c++20 -w -fsyntax-only e.cpp` | ok; 0.33 s, 56 MB | ok; 0.37 s, 56 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # cold` | ok; 3.00 s, 3272 MB | ok; 3.04 s, 3273 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # unchanged` | ok; 0.02 s, 22 MB | ok; 0.03 s, 22 MB |  |
| #675 | `ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # main.cpp edited` | ok; 2.79 s, 3259 MB | ok; 1.81 s, 3265 MB | **CHANGED** |
| #675 | `FTLC_CACHE_VERIFY=1 ftlc --cache -std=c++20 -O3 -w p/*.cpp -o p/app # how m` | function code cache: 16389 reused (verified), 16391 generated; 3.15 s, 3291 MB | function code cache: 16389 reused (verified), 16391 generated; 2.03 s, 3308 MB | **CHANGED** |

