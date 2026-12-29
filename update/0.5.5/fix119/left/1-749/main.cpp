namespace { struct L22 {}; int operator+(L22, L22) { return 7; } }
#include "h0.h"
extern "C" int printf(const char *, ...);
int main() {
  printf("%d ", (S00() + S00()));
}
