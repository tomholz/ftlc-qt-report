# count.py MEMBERS TYPE: 100 function instances read count_members<S>, declared `constexpr TYPE`
import sys
m, kind = int(sys.argv[1]), sys.argv[2]
print(f"""#include <utility>
struct Any {{ template <class T> constexpr operator T() const; }};
template <class T, class... A> constexpr {kind} count_members = [] {{
    if constexpr (requires {{ T{{A{{}}..., Any{{}}}}; }}) return count_members<T, A..., Any>;
    else return sizeof...(A);
}}();
struct S {{ {" ".join(f"int m{i};" for i in range(m))} }};
template <class T, int I> consteval int entry() {{ return int(count_members<T>) + I - I; }}
template <class T, int... I> constexpr int all(std::integer_sequence<int, I...>) {{ return (0 + ... + entry<T, I>()); }}
int main() {{ return all<S>(std::make_integer_sequence<int, 100>{{}}) != 100 * {m}; }}""")
