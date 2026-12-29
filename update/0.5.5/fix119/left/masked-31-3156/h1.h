#ifndef H1
struct S10 {}; struct S10b {};
static inline int eq(S10, S10) { return 5; }
struct S12 { friend int eq(S12, S12) { return 9; } };
#endif
