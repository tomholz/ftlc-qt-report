#pragma once
using fp = int (*)();
static inline fp p() { auto l = [] { return 1; }; return l; }
