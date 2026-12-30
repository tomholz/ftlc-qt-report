#ifndef H0
struct S02 {};
static inline int eq(S02, S02) { return 3; }
namespace q04 { template <class U> struct T {}; template <class U> int eq(T<U>, T<U>) { return 6; } }
using q04::eq;
#endif
