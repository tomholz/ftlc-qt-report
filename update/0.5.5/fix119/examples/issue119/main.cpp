#include "h.h"
int f();
int main() { return f() + (S{1} == S{1} ? 0 : 1); }
