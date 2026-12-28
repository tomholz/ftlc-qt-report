# chain.py <depth> <uses> [auto|int]: the same effect without packs or constraints. depth_of<T, N> reads depth_of<T, N-1>, and
# <uses> instances of a function template read depth_of<T, depth>. The variable template is `constexpr auto` or `constexpr int`.
import sys
m, n, kind = int(sys.argv[1]), int(sys.argv[2]), (sys.argv[3:] or ["auto"])[0]
print(f"""#include <cstdio>
#include <utility>
template <class T, int N> inline constexpr {kind} depth_of = depth_of<T, N - 1> + 1;
template <class T> inline constexpr {kind} depth_of<T, 0> = 0;
template <class T, int I> consteval int entry() {{ return depth_of<T, {m}> + I; }}
template <class T, int... I> constexpr int all(std::integer_sequence<int, I...>) {{ return (0 + ... + entry<T, I>()); }}
int main() {{ std::printf("%d\\n", all<char>(std::make_integer_sequence<int, {n}>{{}})); }}""")
