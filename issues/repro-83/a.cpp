// a.cpp
template <class T> struct meta { static constexpr int v = 1; };
template <class T> struct field { static constexpr int known = meta<T>::v; };
field<int> *f;
template <> struct meta<int> { static constexpr int v = 0; };
int main() { return field<int>::known; }
