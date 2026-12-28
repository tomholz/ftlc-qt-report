struct M { M() {} M(const M &) = delete; };
template<class V> struct Item { V v; V get() const { return v; } };
using T = decltype(&Item<M>::get);
int main() { return 0; }
