#include "h.h"
int fa();
__attribute__((weak)) int w() { return 0; }
int main() { return f(2) + fa() + w(); }
