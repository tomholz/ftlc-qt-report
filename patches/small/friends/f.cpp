#include <stdio.h>
struct A { int v; A(int x) : v(x) {} friend int operator+(const A& a, const A& b) { return a.v + b.v; } };
struct B { operator A() const { return A(3); } };
int main() { B b; printf("%d\n", b + b); }
