#include <cstdio>
template<class T> struct meta;
template<class T> concept named = requires { meta<T>::name; };
template<class T> struct field { static constexpr bool known = named<T>; };
struct S { field<long long>* f; };
template<> struct meta<long long> { static constexpr int name = 1; };
int main() { printf("%d\n", named<long long>); }
