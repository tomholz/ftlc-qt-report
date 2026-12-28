#include <cstdio>
#include <type_traits>
#include <cstddef>
template<std::size_t N, class... Ts> struct nth { using type = Ts...[N]; };
template<class... Ts> struct tup { template<std::size_t I> using at = typename nth<I, Ts...>::type; };
template<std::size_t I, class T> struct elem { T v; };
template<std::size_t I, class Tup> constexpr decltype(auto) get(Tup&& t) {
    using D = std::remove_cvref_t<Tup>;
    using T = typename D::template at<I>;
    return static_cast<T&&>(static_cast<elem<I, T>&>(t).v);
}
template<class... T> struct st : tup<T...>, elem<0, T>... {};
int main() { int x = 7; st<int&> s{{}, {x}}; printf("%d\n", get<0>(static_cast<st<int&>&&>(s))); }
