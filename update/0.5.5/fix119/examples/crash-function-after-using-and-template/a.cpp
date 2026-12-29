namespace q { struct T {}; int f(T) { return 1; } }
using q::f;
template <class U> struct S {};
template <class U> int f(S<U>) { return 2; }
struct L {};
int f(L) { return 0; }
int main() { return f(L()); }
