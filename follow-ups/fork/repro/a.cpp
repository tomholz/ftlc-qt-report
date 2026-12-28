// two files; expected output "1 0"; the fork's --separate from -O1 up prints "0 1"
#include <algorithm>
#include <cstdio>
struct T { long v; };
struct Order { signed char m; };
Order cmp(const T& a, const T& b);
inline bool operator<(const T& a, const T& b) { return cmp(a, b).m < 0; }
inline bool operator>(const T& a, const T& b) { return cmp(a, b).m > 0; }
int main(int argc, char**) { T a{argc}, b{argc + 1}, t = std::min(b, a); if (b < t) std::puts("wrong"); std::printf("%d %d\n", int(a < b), int(a > b)); }
