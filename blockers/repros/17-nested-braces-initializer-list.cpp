#include <initializer_list>
struct P { P(int, int) {} };
struct M { M(std::initializer_list<P>) {} };
int main() { P p(1, 2); M m{{p, p}}; }
