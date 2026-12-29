#include <stdio.h>
struct E {};
struct A { long v; };
struct B { [[no_unique_address]] E e; };
struct Two : A, B {};
Two t{{0x0102030405060708}, {E{}}};
int main() { printf("%lx %d\n", t.v, (int)sizeof(Two)); }
