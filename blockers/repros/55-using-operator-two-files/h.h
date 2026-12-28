#pragma once
#ifdef FOO
#endif
struct S { int v; };
inline bool operator==(S a, S b) { return a.v == b.v; }
namespace q { struct T {}; bool operator==(T, T); }
using q::operator==;
