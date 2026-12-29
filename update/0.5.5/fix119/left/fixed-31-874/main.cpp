#include "h0.h"
extern "C" int printf(const char *, ...);
int main() {
  printf("%d ", (S01b() == S01b()));
}
