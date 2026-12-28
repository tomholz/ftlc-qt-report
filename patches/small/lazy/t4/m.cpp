#include <cstdio>
#include "h.h"
namespace W { static int loc() { return 7; } }
int main() { std::printf("%d %s %d %d\n", inst()->v(), meta(), W::loc(), hh(1)); std::printf("%d\n", cobj(2) + sw<2>(3) * 1000 + sw<4>(1) * 100000 + Bx<int>().g(2)); }
