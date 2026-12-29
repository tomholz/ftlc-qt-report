#ifndef H
#define H

#ifdef FOO
int foo();
#endif
inline unsigned long qh(int k, unsigned long s = 0) { return k + s; }
namespace X {
class R;
using T = decltype(qh(0));
T qh(const R& r, T s = 0) noexcept;
class R { public: R(); explicit R(const char*); R(const R&); int v; friend T qh(const R& r, T s) noexcept; };
}
#endif
