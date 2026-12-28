# Compile time and memory: `__type_pack_element` and `std::tuple_element_t` are cubic when every element of a pack is read
<!-- first line is the issue title; everything below is the body. posted as #865 on 2026-12-28 -->
**Version** (`ftlc --version`): ftlc 0.4.28 (x64-linux)

This is about cost only. The results are correct.

**Command:**

```
python3 gen.py 400 builtin > a.cpp
FTLC_NOCACHE=1 ftlc -std=c++20 a.cpp -o a && ./a; echo "exit $?"
python3 gen.py 400 std > b.cpp
FTLC_NOCACHE=1 ftlc -std=c++20 b.cpp -o b && ./b; echo "exit $?"
```

**Source:**

```python
# gen.py N builtin|std: reads the type of every element of a pack of N types
import sys
n, how = int(sys.argv[1]), sys.argv[2]
nth = {"builtin": "__type_pack_element<I, T...>", "std": "std::tuple_element_t<I, std::tuple<T...>>"}[how]
print(f"""#include <tuple>
#include <utility>
template <int I> struct Field {{ static constexpr int odd = I % 2; }};
template <class... T> struct List {{}};
template <std::size_t I, class L> struct Element;
template <std::size_t I, class... T> struct Element<I, List<T...>> {{ using type = {nth}; }};
template <class S> struct Make;
template <std::size_t... I> struct Make<std::index_sequence<I...>> {{ using type = List<Field<I>...>; }};
template <class L, std::size_t... I> constexpr int count_odd(std::index_sequence<I...>) {{
    return (0 + ... + Element<I, L>::type::odd);
}}
using Seq = std::make_index_sequence<{n}>;
int main() {{ return count_odd<Make<Seq>::type>(Seq{{}}) != {n // 2}; }}""")
```

**Expected:** The cost grows about as the number of types. Libraries use `__type_pack_element` because it is cheap in other compilers.

**Got:** `exit 0` both times. Best of 3 runs, and peak memory (maximum resident set size):

| Types | ftlc, `builtin` | ftlc, `std` | ftlc with the change below, `builtin` | g++ 16.2.1, `builtin` | g++, `std` |
|---|---|---|---|---|---|
| 100 | 0.04 s, 43 MB | 0.04 s, 49 MB | 0.00 s, 24 MB | 0.09 s, 46 MB | 0.09 s, 47 MB |
| 200 | 0.24 s, 172 MB | 0.25 s, 180 MB | 0.02 s, 32 MB | 0.09 s, 47 MB | 0.10 s, 52 MB |
| 400 | 1.67 s, 1006 MB | 1.66 s, 1018 MB | 0.06 s, 60 MB | 0.11 s, 54 MB | 0.14 s, 67 MB |

From 200 to 400 types the time grows 7 times and the memory 6 times.

**Cause:** in `src/rt/prelude/array_optional.hpp:652`, `__type_pack_element` is an alias of `__ftl_nth<N, Ts...>`, which takes off one type per step. Reading all elements of a pack of n types makes about n²/2 instances, each with a list of up to n types.

**What I tried:** finding the element through a base class, so that a pack needs one class with n small bases. A real builtin would be better still.

<details>
<summary>Reference patch for 0.4.28</summary>

```diff
--- src/rt/prelude/array_optional.hpp
+++ src/rt/prelude/array_optional.hpp
@@ -649,8 +649,13 @@
     return c < 0 ? -1 : c == 0 ? 0 : 1;
   }
 }
-template <unsigned long N, class T, class... R> struct __ftl_nth { using type = typename __ftl_nth<N - 1, R...>::type; };
-template <class T, class... R> struct __ftl_nth<0, T, R...> { using type = T; };
+template <unsigned long I, class T> struct __ftl_nth_leaf { using type = T; };
+template <class S, class... Ts> struct __ftl_nth_all;
+template <unsigned long... I, class... Ts> struct __ftl_nth_all<index_sequence<I...>, Ts...> : __ftl_nth_leaf<I, Ts>... {};
+template <unsigned long N, class T> __ftl_nth_leaf<N, T> __ftl_nth_pick(__ftl_nth_leaf<N, T>*);
+template <unsigned long N, class... Ts> struct __ftl_nth {
+  using type = typename decltype(__ftl_nth_pick<N>(static_cast<__ftl_nth_all<index_sequence_for<Ts...>, Ts...>*>(nullptr)))::type;
+};
 template <unsigned long N, class... Ts> using __type_pack_element = typename __ftl_nth<N, Ts...>::type;
 template <class L, class... Us> struct __ftl_tup_const_assignable;
 template <class... Ts, class... Us> struct __ftl_tup_const_assignable<tuple<Ts...>, Us...> {
```

</details>

What I ran: a compiler built from the 0.4.28 source with this change, against an unchanged one built the same way. Both write byte-identical files for ftlc's own source (`src/unity.cpp`, `-O3`) and for the 51 programs in `src/tools/train`, each compiled alone and together with a second C++ file. 19 QtCore test programs also print the same as with g++; for those the change was part of a compiler with other local fixes, because the release cannot build QtCore. I have not run ftlc's own tests, because the release does not include them.
