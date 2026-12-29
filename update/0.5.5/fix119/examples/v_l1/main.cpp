#include "h.h"
#include "l.h"
int f();
int main() { return f() + (L<S>() == L<S>() ? 0 : 1); }
