#include "h.h"
double useDeduced(); int held(); int vec(); const char *wordB();
inline int hdr(int x) { return x + 1; }
static int helper() { return 30; }
int main() {
    Base *a = makeA(), *b = makeB(), c;
    trace("ids", a->id() * 10000 + b->id() * 100 + c.id());
    trace("fromA", fromA()); trace("fromB", fromB()); trace("late", lateA());
    percopyA(); trace("percopyA", percopyA()); trace("percopyB", percopyB() * 10 + percopy);
    trace("bump", bumpA() * 10 + bumpB());
    for (int i = 0; table[i]; ++i) trace("table", table[i](5));
    S s(4); trace("S", s.m() * 100 + fr(s)); trace("order", order()); trace("ded", int(useDeduced() * 10));
    trace("held", held() * 100 + vec()); trace(wordB(), hdr(helper())); delete a; delete b;
}
