#include <type_traits>
namespace d { template<class T,class U,class = std::enable_if_t<std::is_floating_point_v<T> == std::is_floating_point_v<U>>> struct P { using type = decltype(T() + U()); }; }
template<class T,class U> using Pr = typename d::P<T,U>::type;
template<class T> const T &b(const T &, const T &v, const T &) { return v; }
template<class T,class U> Pr<T,U> b(const T &, const T &v, const U &) { return v; }
template<class T,class U> Pr<T,U> b(const U &, const T &v, const T &) { return v; }
int main() { double p = 0; return b<double>(0, p, 1); }
