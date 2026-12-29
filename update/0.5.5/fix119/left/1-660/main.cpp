#include "h0.h"
extern "C" int printf(const char *, ...);
int main() {
  printf("%d ", (S02<int>() == S02<int>()));
}
