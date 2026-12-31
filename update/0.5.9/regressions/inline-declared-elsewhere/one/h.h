#pragma once
inline int f(int);
static int g(int x) { auto l = [x] { return x; }; return l(); }
int f(int x) { return x + 1; }
