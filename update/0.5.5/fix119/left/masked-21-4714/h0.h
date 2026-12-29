#pragma once
#ifdef FOO
#endif
struct S01 { friend int operator==(S01, S01) { return 1; } };
struct S04 {};
static inline int operator==(S04, S04) { return 4; }
