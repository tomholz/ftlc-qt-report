// a.cpp
namespace n { template <class T> struct B { int f() { return 0; } }; }
int main() { int (n::B<int>::*p)() = &n::B<int>::f; n::B<int> b; return (b.*p)(); }
