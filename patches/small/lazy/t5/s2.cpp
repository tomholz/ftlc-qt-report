#include "h.h"
namespace { int suites() { return 2; } int run(int o) { return suites() + o; } struct Local { int v = 0; }; }
static reglib::Reg reg("s2", run, 2 == 2);
