#include "h0.h"
extern "C" int printf(const char *, ...);
int main() {
  printf("%d ", eq(S02(), S02()));
}
