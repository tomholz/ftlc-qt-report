namespace { template <class T> struct L20 {}; template <class T> int eq(L20<T>, L20<T>) { return 12; } }
#include "h1.h"
namespace w21 { struct T {}; inline int eq(T, T) { return 13; } }
using w21::eq;
void u2() {
}