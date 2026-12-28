#include "h.h"
namespace { int suites() { return 3; } int run(int o) { return suites() + o; } struct Local { int v = 0; }; }
static reglib::Reg reg("s3", run, 3 == 2);
