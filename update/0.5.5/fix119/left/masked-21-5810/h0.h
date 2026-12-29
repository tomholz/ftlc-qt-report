#pragma once
#ifdef FOO
#endif
struct S00 {}; struct S00b {};
static inline int operator+(S00, S00) { return 1; }
struct S01 {}; struct S01b {};
inline int operator+(S01b, S01b) { return 4; }
