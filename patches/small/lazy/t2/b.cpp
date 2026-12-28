#include "h.h"
#include <algorithm>
#include <vector>
#include <stdexcept>
typedef long T; static int count = 9;
static bool operator==(const Q &a, const Q &b) { return a.v == b.v; }
template<class V> int lib::X::t(V v) const { return int(v) + count; }
namespace { struct Sq : Shape { int area() const override { return -count; } }; }
struct Guard { int &r; ~Guard(); }; Guard::~Guard() { r += 100; }
int thrower(int x) { if (x > 2) throw std::runtime_error("x" + std::to_string(x)); return x; }
int run2() try { int r = (Q{1} == Q{1}) + (P{1} == P{1}); { Guard g{r}; } Sq s; r += s.area(); r += lib::X().t(2.5) + lib::X().h(); std::vector<int> v{3, 1, 2}; std::sort(v.begin(), v.end(), [](int a, int b) { return a > b; }); r += v[0]; return r + thrower(3); } catch (const std::exception &e) { return e.what()[1]; }
extern "C" int back(int x) { return x + count + int(sizeof(T)); }
int run3() { auto f = [](auto x) { return lib::g(x) + cfun(int(sizeof(T))); }; int (lib::X::*p)() const = &lib::X::h; lib::X x; return f(1) + (x.*p)(); }
