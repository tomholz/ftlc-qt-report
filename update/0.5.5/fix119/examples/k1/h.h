#pragma once
#ifdef FOO
#endif
struct S { int v; };
inline bool operator==(S a, S b) { return a.v == b.v; }
struct F { friend bool operator==(F, F) { return true; } };
