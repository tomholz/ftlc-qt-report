struct S01 {};
int eq(S01, S01);
struct S02 {};
static inline int eq(S02, S02) { return 5; }
