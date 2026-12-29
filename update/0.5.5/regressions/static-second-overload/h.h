#pragma once
#ifdef FOO
#endif
namespace n {}
struct P {};
struct Q {};
static int f(P) { return 1; }
static int f(Q) { return 0; }
