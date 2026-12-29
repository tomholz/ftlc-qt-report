#define FOO
#include "h.h"
template <class T> struct E {};
template <class T> static bool operator==(E<T>, E<T>) { return true; }
int f() { return S() == S() ? 0 : 1; }
