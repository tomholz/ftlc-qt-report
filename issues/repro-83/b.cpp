// b.cpp
template <class T> struct meta;
template <class T> concept named = requires { meta<T>::name; };
template <class T> struct field { static constexpr bool known = named<T>; };
field<int> *f;
template <> struct meta<int> { static constexpr int name = 1; };
int main() { return named<int> ? 0 : 1; }
