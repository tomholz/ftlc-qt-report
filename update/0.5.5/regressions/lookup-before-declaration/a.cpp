#include "h.h"
namespace X { R::R() : v(1) {} R::R(const R& o) : v(o.v) {} T qh(const R& r, T s) noexcept { return r.v + s; } }
