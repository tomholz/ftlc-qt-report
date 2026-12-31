#pragma once
static inline int f() { struct L { int v = K; }; return L{}.v; }
