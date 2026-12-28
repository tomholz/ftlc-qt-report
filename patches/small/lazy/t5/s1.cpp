#include "h.h"
namespace { int suites() { return 1; } int run(int o) { return suites() + o; } struct Local { int v = 0; }; }
static reglib::Reg reg("s1", run, 1 == 2);
