#ifndef H0
#define H0
#ifdef FOO
#endif
struct S01 { friend int eq(S01, S01) { return 1; } };
struct S03 {}; struct S03b {};
static inline int eq(S03, S03) { return 3; }
static inline int eq(S03b, S03b) { return 5 + eq(S03(), S03()); }
#endif
