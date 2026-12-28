# C++26 pack indexing: a member `using type = T...[I];` gives a silently wrong type, and valid uses are rejected
<!-- PROBABLY A DUPLICATE of #359 ("C++26 pack indexing (P2662): sizeof(T...[I]) through an alias silently yields zero"): compare before posting -->
<!-- first line is the issue title; everything below is the body. DRAFT, held: probably covered by #359; could not be tested against the fix proposed there -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

**Command:**

```
ftlc -std=c++26 a.cpp -o a && ./a; echo "exit $?"
ftlc -std=c++26 b.cpp -o b
ftlc -std=c++26 c.cpp -o c
```

**Source:**

```cpp
// a.cpp
template <int I, class... T> struct nth { using type = T...[I]; };
int main() { return sizeof(nth<0, char>::type) == 1 ? 0 : 1; }
```

```cpp
// b.cpp
struct A { static constexpr int v = 0; };
template <int I, class... T> struct nth { using type = T...[I]; };
int main() { return nth<0, A>::type::v; }
```

```cpp
// c.cpp
template <class... T> int f() { T...[0] x = 0; return x; }
int main() { return f<int>(); }
```

**Expected:** All three compile and exit 0, as with GCC 16.2.1 (`-std=c++26 -pedantic-errors`).

**Got:** `a.cpp` compiles without a message and exits 1. The other two are rejected:

```
b.cpp:4:36: error: expected '(' but found '::'
  4 │ int main() { return nth<0, A>::type::v; }
    │                                    ^^

1 error
```

```
c.cpp:2:41: error: expected ';' but found 'identifier'
  2 │ template <class... T> int f() { T...[0] x = 0; return x; }
    │                                         ^
    note: in instantiation of 'f<int>'
  3 │ int main() { return f<int>(); }
    │                     - required from here
```

(The last message is followed by a second error that `x` is undeclared.)
