// b.cpp
#include <vector>
struct S {
    int a = 7;
};
using C = std::vector<S>;
int main() {
    auto s = C::value_type{};
    auto r = C::const_reverse_iterator();
    return s.a + (r == C::const_reverse_iterator{});
}
