#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>
#include "h.h"
namespace { struct Suite { std::string name; reglib::Main m; bool one; }; std::vector<Suite> &suites() { static std::vector<Suite> s; return s; } }
static int calls = 0;
reglib::Reg::Reg(const char *file, Main m, bool one) { ++calls; std::string name(file); suites().push_back({name, m, one}); }
int main() { auto &s = suites(); std::sort(s.begin(), s.end(), [](const Suite &a, const Suite &b) { return a.name < b.name; }); int r = calls; for (auto &x : s) r = r * 10 + x.m(int(x.one)); std::printf("%d %d\n", int(s.size()), r); }
