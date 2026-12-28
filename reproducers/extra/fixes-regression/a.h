#if 0
#endif
#ifndef A_H
#define A_H
struct A { int a = 1; };
template <class T> int measure(const A& x, const T&) { return x.a; }
#endif
