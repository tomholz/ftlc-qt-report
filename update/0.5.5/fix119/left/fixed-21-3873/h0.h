#ifndef H0
struct S01 {}; struct S01b {};
static inline int eq(S01, S01) { return 4; }
struct S02 {};
inline int eq(S02, S02) { return 7; }
#endif
