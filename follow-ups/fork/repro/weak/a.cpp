#include <cstdio>
__attribute__((weak)) int f();
int main() { std::printf("%d\n", f ? f() : -1); }
