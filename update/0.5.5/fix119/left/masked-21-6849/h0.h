struct S01 {}; struct S01b {};
static inline int eq(S01, S01) { return 2; }
struct S02 { friend int eq(S02, S02) { return 5; } };
