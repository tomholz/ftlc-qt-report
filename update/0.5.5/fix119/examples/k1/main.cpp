#include "h.h"
int f();
int m();
int main() { return f() + m() + (S{1} == S{1} ? 0 : 1); }
