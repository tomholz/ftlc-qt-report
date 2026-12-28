#include "u.h"
U::U() : d(0) {}
U::U(const U &o) : d(o.d) {}
int main() { U u; U v(u); return v.d; }
