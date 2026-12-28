<!-- comment on #92 (class templates are instantiated when they are named). DRAFT, held: #92 already has wrong-result examples of the same cause in its comments -->
This can also give a wrong result without a message (0.4.28, x64-linux). Naming `field<int>` through a pointer makes the instance, and that fixes the value of its static member before the specialization `meta<int>` is declared:

```cpp
// a.cpp
template <class T> struct meta { static constexpr int v = 1; };
template <class T> struct field { static constexpr int known = meta<T>::v; };
field<int> *f;
template <> struct meta<int> { static constexpr int v = 0; };
int main() { return field<int>::known; }
```

```
ftlc -std=c++23 a.cpp -o a && ./a; echo $?
```

Expected: 0, as with GCC 16.2.1 (`-std=c++23 -pedantic-errors`), which makes the instance only in `main`. Got: 1. Without the line `field<int> *f;` ftlc gives 0.

The same happens to a concept. Its answer for `int` is taken too early and then kept for the whole program:

```cpp
// b.cpp
template <class T> struct meta;
template <class T> concept named = requires { meta<T>::name; };
template <class T> struct field { static constexpr bool known = named<T>; };
field<int> *f;
template <> struct meta<int> { static constexpr int name = 1; };
int main() { return named<int> ? 0 : 1; }
```

```
ftlc -std=c++23 b.cpp -o b && ./b; echo $?
```

Expected: 0. Got: 1, although `main` does not mention `field` at all.
