#define FOO
#include "h0.h"
extern "C" int printf(const char *, ...);
void u0() {
  printf("%d ", (S01b() + S01b()));
}
