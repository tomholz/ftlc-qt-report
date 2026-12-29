namespace { struct L10 {}; int operator+(L10, L10) { return 8; } }
#include "h0.h"
template <class T> struct L11 {};
template <class T> static int operator+(L11<T>, L11<T>) { return 9; }
