#pragma once
template <class F> int call(F g) { return g(); }
static inline int f(int x) { return call([x] { return x + K; }); }
