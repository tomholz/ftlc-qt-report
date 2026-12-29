#define FOO
#include "h.h"
template <class T> struct E {};
template <class T> static bool operator==(E<T>, E<T>) { return true; }
int m() { return E<int>() == E<int>() ? 0 : 1; }
