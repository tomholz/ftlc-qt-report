#include "h.h"
int g_x = 1;
static int helper() { return 10; }
namespace { struct L : Base { int id() const override { return helper() + secret(); } int secret() const; }; int anon() { return 5; } }
int L::secret() const { return anon(); }
Base *makeA() { return new L; }
int f(long) { return 1; }
int early() { return f(1); }
int f(int) { return 2; }
namespace N { int shadow() { return g_x; } int g_x = 99; }
struct Tag1 { }; int pick(Tag1) { return 11; }
int fromA() { return helper() * 100 + early() * 10 + N::shadow(); }
int lateA() { return viaT(Tag1{}); }
int percopyA() { return ++percopy; }
int bumpA() { bump(); return bump(); }
Base::~Base() {} int Base::unused() const { return 7; }
enum { K = 3 }; typedef int Num; Num conv(Num n) { return n + K; }
int order() { return conv(1); }
static const char *const words[] = { "a1", "a2" };
int trace(const char *s, int v) { std::printf("%s%s=%d\n", words[1], s, v); return v; }
