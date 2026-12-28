#include "h.h"
int main() { std::printf("%d\n", run1()); std::printf("%d\n", run2()); std::printf("%d\n", run3()); Shape *s = mk(5); std::printf("%s %d %d\n", s->name(), s->area(), Shape::count); delete s; std::printf("%d %d\n", Shape::count, inl(10)); }
