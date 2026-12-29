namespace { struct L00 {}; int eq(L00, L00) { return 3; } }
#include "h0.h"
extern "C" int printf(const char *, ...);
void u0() {
  printf("%d ", eq(S00(), S00()));
}
