#pragma once
#ifdef FOO
#endif
struct S00 {};
static inline int operator==(S00, S00) { return 1; }
