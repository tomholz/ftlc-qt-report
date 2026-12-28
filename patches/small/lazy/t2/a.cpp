#include "h.h"
int Shape::count = 0;
typedef int T; enum E { One = 1 };
namespace n1 { T val() { T x = 7; return x / 2; } enum { One = 50 }; typedef double T; int one() { return One; } }
namespace n2 { int which() { return ::One; } int uses() { return One; } enum { One = 60 }; }
struct Outer { struct In { int v = 3; }; int get(); In in; };
int Outer::get() { struct Loc { int f() { return 4; } }; In i; return i.v + Loc().f(); }
static bool operator==(const Q &a, const Q &b) { return a.v == b.v + 1; }
bool cmpA(Q a, Q b) { return a == b; }
namespace { struct Sq : Shape { int n; Sq(int n) : n(n) {} int area() const override; const char *name() const override { return "sq"; } }; }
int Sq::area() const { return n * n; }
Shape *mk(int k) { return new Sq(k); }
int ov(double) { return 1; } int callOv() { return ov('a'); } int ov(char) { return 2; }
template<class U> int tm(U u) { return int(sizeof(u)); } template<> int tm<char>(char) { return 100; }
int callTm() { return tm('c') + tm(1); }
static std::map<std::string, int (*)()> reg = { {"one", callOv}, {"tm", callTm} };
int run1() { int r = 0; for (auto &p : reg) r = r * 10 + p.second(); return r + n1::val() * 1000 + n1::one() * 10000 + (n2::which() + n2::uses()) * 1000000 + Outer().get() + cmpA({3}, {2}); }
int lib::g(int x) { return x + inl(1); } int lib::X::h() const { return g(2) + back(1); }
