#include "h.h"
#include <vector>
static int helper() { return 20; }
namespace { struct L : Base { int id() const override { return helper() + secret(); } int secret() const; }; int anon() { return 6; } }
int L::secret() const { return anon(); }
Base *makeB() { return new L; }
int fromB() { return helper(); }
int percopyB() { return ++percopy; }
int bumpB() { return bump(); }
static int neg(int x) { return -x; }
static int plus(int x) { return x + 1; }
int (*table[])(int) = { neg, plus, twice, nullptr };
int twice(int x) { return 2 * x; }
S::S(int a) : v(a) {} int S::m() const { return v + helper(); }
int fr(const S &s) { return s.v * 3; }
enum { K = 30 }; typedef long Num; static Num conv(Num n) { return n + K; }
int unusedB() { return int(conv(2)); }
static const char *const words[] = { "b1", "b2" };
const char *wordB() { return words[0]; }
[[gnu::constructor]] static void ctor() { trace("ctor", helper()); }
constexpr int cube(int x) { return x * x * x; }
static_assert(cube(3) == 27);
auto deduced() { return 4.5; }
double useDeduced() { return deduced() + cube(2); }
struct Reg { Reg(int v) { trace("reg", v + helper()); } }; static Reg reg(1);
template<class T> struct Holder { T t; int get() const; }; template<class T> int Holder<T>::get() const { return int(t) + helper(); }
int held() { return Holder<int>{4}.get(); }
using namespace std; int vec() { vector<int> v{1, 2, 3}; return int(v.size()) + helper(); }
