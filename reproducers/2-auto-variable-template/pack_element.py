# pack_element.py <types> [builtin|index|std]: reads the type of every element of a pack of <types> types, with
# __type_pack_element<I, T...>, with C++26 pack indexing T...[I], or with std::tuple_element_t.
import sys
n, how = int(sys.argv[1]), (sys.argv[2:] or ["builtin"])[0]
nth = {"builtin": "using type = __type_pack_element<I, T...>;", "index": "using type = T...[I];",
       "std": "using type = std::tuple_element_t<I, std::tuple<T...>>;"}[how]
print(f"""#include <cstdio>
#include <tuple>
#include <utility>
template <class T, std::size_t I> struct Field {{ static constexpr bool odd = I % 2; }};
template <class... T> struct List {{}};
template <std::size_t I, class L> struct Element;
template <std::size_t I, class... T> struct Element<I, List<T...>> {{ {nth} }};
template <class S> struct Make;
template <std::size_t... I> struct Make<std::index_sequence<I...>> {{ using type = List<Field<int, I>...>; }};
template <class L, std::size_t... I> constexpr int count_odd(std::index_sequence<I...>) {{ return (0 + ... + Element<I, L>::type::odd); }}
int main() {{ using I = std::make_index_sequence<{n}>; std::printf("%d\\n", count_odd<Make<I>::type>(I{{}})); }}""")
