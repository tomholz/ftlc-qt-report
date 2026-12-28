#include "h.h"
namespace W { class Plug : public P { public: int v() override; }; static int loc() { return 40; } int Plug::v() { return hh(loc()); } }
#include "pl.moc"
static int swl(int x) { return x * 5; } template<> int sw<2>(int x) { return swl(x); } template<> int Bx<int>::g(int x) { return swl(x) + 1; }
