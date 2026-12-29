#pragma once
#ifdef FOO
#endif
namespace n {}
struct S {};
inline bool operator==(S, S) { return true; }
struct F { friend bool operator==(F, F) { return true; } };
