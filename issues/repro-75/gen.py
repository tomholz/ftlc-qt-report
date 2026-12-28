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
