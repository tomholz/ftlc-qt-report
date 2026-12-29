struct S01 {}; struct S01b {};
static inline int operator+(S01, S01) { return 3; }
static inline int operator+(S01b, S01b) { return 4 + (S01() + S01()); }
namespace q02 { template <class U> struct T {}; template <class U> int operator+(T<U>, T<U>) { return 5; } }
using q02::operator+;
struct S03 {};
inline int operator+(S03, S03) { return 6; }
