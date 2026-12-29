#include "h1.h"
extern "C" int printf(const char *, ...);
int main() {
  printf("%d ", eq(S12(), S12()));
}
