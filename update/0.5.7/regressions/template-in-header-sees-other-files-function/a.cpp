#include "p.h"
Var operator+(const Var& a, const Var& b);
Var operator+(const Var& a, const Var& b) { return a; }
int fa() { return (Var(L{"x"}) + Var(L{"y"})).n; }
