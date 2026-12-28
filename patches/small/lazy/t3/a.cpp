#include "h.h"
#include "k.h"
int seen = 0; static void done(R::FE::Kind k) { seen += int(k); }
T co(int &x) { struct G { int &e; ~G() { done(R::FE::Kind::I); ++e; } }; { G g{x}; co_await std::suspend_never{}; } co_return x * 2; }
