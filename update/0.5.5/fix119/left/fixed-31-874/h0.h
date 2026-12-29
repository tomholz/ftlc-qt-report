struct S01 {}; struct S01b {};
static inline int operator==(S01, S01) { return 1; }
static inline int operator==(S01b, S01b) { return 2 + (S01() == S01()); }
namespace q02 { struct T {}; inline int operator==(T, T) { return 3; } }
using q02::operator==;
struct S03 {};
inline int operator==(S03, S03) { return 4; }
