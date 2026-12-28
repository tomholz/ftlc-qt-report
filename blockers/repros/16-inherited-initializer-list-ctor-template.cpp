#include <initializer_list>
struct B { template<class U = int> B(std::initializer_list<long>) {} };
struct S : B { using B::B; };
void f(S) {}
int main() { f({1L}); }
