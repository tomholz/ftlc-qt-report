#define FOO
namespace w10 { struct T {}; inline int operator+(T, T) { return 5; } }
using w10::operator+;
#include "h0.h"
