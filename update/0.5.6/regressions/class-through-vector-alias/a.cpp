// a.cpp
#include <vector>
using C = std::vector<int>;
int main() {
    C v{1, 2, 3};
    C* p = &v;
    auto it = p ? p->cbegin() : C::const_iterator{};
    return (it == v.cbegin()) + (C::iterator() == C::iterator{});
}
