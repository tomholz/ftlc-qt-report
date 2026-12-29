#include "h0.h"
namespace w01 { struct T {}; inline int eq(T, T) { return 8; } }
using w01::eq;
extern "C" int printf(const char *, ...);
void u0() {
  printf("%d ", eq(S03b(), S03b()));
}
