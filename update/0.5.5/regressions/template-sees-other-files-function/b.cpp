#include "s.h"
Str::Str(L) : n(1) {} Str::Str(C) : n(2) {} Var::Var(L) : n(3) {} Var::Var(char16_t) : n(4) {} Var::Var(const Str&) : n(5) {} C::C(char16_t) {}
struct R { template <typename T> int set(T&& t) { return (L{"k"} + u':').n; } };
int main() { return R().set(1) == 1 ? 0 : 1; }
