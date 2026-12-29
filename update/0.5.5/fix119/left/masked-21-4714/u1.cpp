namespace w10 { struct T {}; inline int operator==(T, T) { return 7; } }
using w10::operator==;
#include "h1.h"
