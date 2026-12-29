#ifndef H0
#define H0
#ifdef FOO
#endif
template <class T> struct S01 { T t; };
template <class T> int operator+(S01<T>, S01<T>) { return 2; }
struct S02 {}; struct S02b {};
static inline int operator+(S02, S02) { return 3; }
static inline int operator+(S02b, S02b) { return 4 + (S02() + S02()); }
#endif
