struct S00 {};
static inline int eq(S00, S00) { return 1; }
struct S01 { friend int eq(S01, S01) { return 2; } };
