#pragma once
#ifdef FOO
#endif
enum E { e1 = 1 };
static unsigned operator~(E) { return 0u; }
static int g() { return ~e1 == 0u ? 0 : 1; }
