namespace { struct L12 {}; int eq(L12, L12) { return 7; } }
#include "h0.h"
template <class T> struct L10 {};
template <class T> static int eq(L10<T>, L10<T>) { return 6; }
extern "C" int printf(const char *, ...);
int main() {
  printf("%d ", eq(S00(), S00()));
}
int eq(S00, S00) { return 1; }
