#pragma once
template <class T> static int v = 1;
static inline int g() { struct L { int a; }; return L{2}.a; }
