#ifndef H0
#define H0
#ifdef FOO
#endif
struct S02 {}; struct S02b {};
static inline int eq(S02, S02) { return 3; }
#endif