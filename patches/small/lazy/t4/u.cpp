#include "h.h"
extern "C" int cf(int);
static P *keep = inst(); int cobj(int x) { return keep->v() + cf(x); }
