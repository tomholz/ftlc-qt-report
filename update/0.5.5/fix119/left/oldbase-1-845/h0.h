struct S00 {}; struct S00b {};
static inline int operator+(S00, S00) { return 1; }
struct S01 {};
int operator+(S01, S01);
