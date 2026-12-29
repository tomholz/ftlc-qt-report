template <class T> struct L00 {};
template <class T> static int operator==(L00<T>, L00<T>) { return 10; }
#include "h1.h"
extern "C" int printf(const char *, ...);
void u0() {
  printf("%d ", (S00() == S00()));
}
