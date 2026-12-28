# chain.py DEPTH TYPE: 4000 function instances read depth_of<char, DEPTH>, declared `constexpr TYPE`
import sys
m, kind = int(sys.argv[1]), sys.argv[2]
print(f"""#include <utility>
template <class T, int N> constexpr {kind} depth_of = depth_of<T, N - 1> + 1;
template <class T> constexpr {kind} depth_of<T, 0> = 0;
template <class T, int I> consteval int entry() {{ return depth_of<T, {m}> + I - I; }}
template <class T, int... I> constexpr int all(std::integer_sequence<int, I...>) {{ return (0 + ... + entry<T, I>()); }}
int main() {{ return all<char>(std::make_integer_sequence<int, 4000>{{}}) != 4000 * {m}; }}""")
