#include "v.h"
namespace { constexpr int secret(int x) { return x + 40; } struct Sq : Sh { int area() const override { return side() * 2; } int side() const; }; int hid = 6; }
int Sq::side() const { return secret(1); }
static Sq sq; Sh &shape() { return sq; }
int make(int x) { return secret(x) + hid; }
int Cn::total = 0; Cn::Cn(int a) : n(secret(a)) { total += n; } int Cn::get() const { return n + hid; }
#include "v1.moc"
