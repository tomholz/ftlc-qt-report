#include "top.h"
#include <stdio.h>
int main() { auto f = [](const A& x) { return measure(x, x.a); }; printf("%d\n", f(A())); }
