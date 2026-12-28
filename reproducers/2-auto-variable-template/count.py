# count.py <members> <uses> [auto|size_t]: an aggregate with <members> members; a variable template counts them by trying
# T{any}, T{any, any}, ... (as the JSON library glaze does), and <uses> instances of a function template read the count.
# The variable template is declared `constexpr auto` or `constexpr std::size_t`; nothing else differs.
import sys
m, n, kind = int(sys.argv[1]), int(sys.argv[2]), (sys.argv[3:] or ["auto"])[0].replace("size_t", "std::size_t")
print(f"""#include <cstdio>
#include <utility>
struct Any {{ template <class T> constexpr operator T() const; }};
template <class T, class... A> inline constexpr {kind} count_members = [] {{
    if constexpr (requires {{ T{{A{{}}..., Any{{}}}}; }}) return count_members<T, A..., Any>;
    else return sizeof...(A);
}}();
struct S {{ {" ".join(f"int m{i};" for i in range(m))} }};
template <class T, std::size_t I> consteval std::size_t entry() {{ return count_members<T> + I; }}
template <class T, std::size_t... I> constexpr std::size_t all(std::index_sequence<I...>) {{ return (0 + ... + entry<T, I>()); }}
int main() {{ std::printf("%zu\\n", all<S>(std::make_index_sequence<{n}>{{}})); }}""")
