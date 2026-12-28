#include <cstdio>
struct A { static constexpr int v = 5; };
template<int I, class... T> struct nth { using type = T...[I]; };
template<int I, class... T> constexpr int get() { return nth<I, T...>::type::v; }
int main() { printf("%d\n", get<0, A>()); }
