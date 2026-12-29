template <class T> struct L10 {};
template <class T> static int operator==(L10<T>, L10<T>) { return 8; }
#include "h0.h"
