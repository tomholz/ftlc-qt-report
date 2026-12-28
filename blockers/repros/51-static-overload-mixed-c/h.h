#pragma once
#include <string>
#ifdef FOO
#endif
namespace n {}
static int f(int) { return 1; }
static int f(const std::string &) { return 0; }
static int g() { return f(std::string()); }
